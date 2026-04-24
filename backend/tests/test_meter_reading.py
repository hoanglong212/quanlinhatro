from datetime import date
from decimal import Decimal

from app.models.invoice import Invoice
from app.models.enums import UserRole


def _meter_reading_payload(room_id: int, **overrides):
    payload = {
        "room_id": room_id,
        "month": "2026-01",
        "previous_electric": "100.00",
        "current_electric": "150.00",
        "previous_water": "20.00",
        "current_water": "30.00",
        "note": None,
    }
    payload.update(overrides)
    return payload


def test_create_meter_reading_happy_path(client, create_user, create_room, auth_headers):
    owner = create_user(email="owner@example.com")
    room = create_room(owner_id=owner.id, name="M101")

    response = client.post(
        "/api/v1/meter-readings",
        json=_meter_reading_payload(room.id),
        headers=auth_headers(owner.email),
    )

    assert response.status_code == 201
    body = response.json()
    assert body["room_id"] == room.id
    assert body["month"] == "2026-01"
    assert body["previous_electric"] == "100.00"
    assert body["current_electric"] == "150.00"
    assert body["previous_water"] == "20.00"
    assert body["current_water"] == "30.00"


def test_create_meter_reading_autofills_previous_values_from_latest_reading(
    client,
    create_user,
    create_room,
    auth_headers,
):
    owner = create_user(email="owner@example.com")
    room = create_room(owner_id=owner.id, name="M101A")
    headers = auth_headers(owner.email)
    january_response = client.post(
        "/api/v1/meter-readings",
        json=_meter_reading_payload(
            room.id,
            month="2026-01",
            previous_electric="100.00",
            current_electric="150.00",
            previous_water="20.00",
            current_water="30.00",
        ),
        headers=headers,
    )

    february_response = client.post(
        "/api/v1/meter-readings",
        json=_meter_reading_payload(
            room.id,
            month="2026-02",
            previous_electric=None,
            previous_water=None,
            current_electric="170.00",
            current_water="40.00",
        ),
        headers=headers,
    )

    assert january_response.status_code == 201
    assert february_response.status_code == 201
    assert february_response.json()["previous_electric"] == "150.00"
    assert february_response.json()["previous_water"] == "30.00"
    assert february_response.json()["current_electric"] == "170.00"
    assert february_response.json()["current_water"] == "40.00"


def test_create_meter_reading_without_previous_values_fails_when_no_history(
    client,
    create_user,
    create_room,
    auth_headers,
):
    owner = create_user(email="owner@example.com")
    room = create_room(owner_id=owner.id, name="M101B")

    response = client.post(
        "/api/v1/meter-readings",
        json=_meter_reading_payload(
            room.id,
            month="2026-01",
            previous_electric=None,
            previous_water=None,
        ),
        headers=auth_headers(owner.email),
    )

    assert response.status_code == 422
    assert response.json() == {
        "detail": "Current readings must be greater than or equal to previous readings."
    }


def test_unauthenticated_access_to_meter_reading_endpoints_returns_401(client):
    requests = [
        ("post", "/api/v1/meter-readings", _meter_reading_payload(1)),
        ("get", "/api/v1/meter-readings", None),
        ("get", "/api/v1/meter-readings/1", None),
        ("get", "/api/v1/meter-readings/room/1", None),
        ("put", "/api/v1/meter-readings/1", {"current_electric": "160.00"}),
        ("delete", "/api/v1/meter-readings/1", None),
    ]

    for method, url, json_payload in requests:
        response = client.request(method.upper(), url, json=json_payload)

        assert response.status_code == 401
        assert response.json() == {"detail": "Could not validate credentials."}


def test_tenant_cannot_access_meter_reading_endpoints(client, create_user, auth_headers):
    tenant = create_user(email="tenant@example.com", role=UserRole.TENANT)
    headers = auth_headers(tenant.email)
    requests = [
        ("post", "/api/v1/meter-readings", _meter_reading_payload(1)),
        ("get", "/api/v1/meter-readings", None),
        ("get", "/api/v1/meter-readings/1", None),
        ("get", "/api/v1/meter-readings/room/1", None),
        ("put", "/api/v1/meter-readings/1", {"current_electric": "160.00"}),
        ("delete", "/api/v1/meter-readings/1", None),
    ]

    for method, url, json_payload in requests:
        response = client.request(method.upper(), url, json=json_payload, headers=headers)

        assert response.status_code == 403
        assert response.json() == {"detail": "Not enough permissions."}


def test_duplicate_meter_reading_month_returns_409(
    client,
    create_user,
    create_room,
    auth_headers,
):
    owner = create_user(email="owner@example.com")
    room = create_room(owner_id=owner.id, name="M102")
    headers = auth_headers(owner.email)
    payload = _meter_reading_payload(room.id)

    first_response = client.post("/api/v1/meter-readings", json=payload, headers=headers)
    second_response = client.post("/api/v1/meter-readings", json=payload, headers=headers)

    assert first_response.status_code == 201
    assert second_response.status_code == 409
    assert second_response.json() == {
        "detail": "Meter reading already exists for this room and month."
    }


def test_update_meter_reading_month_to_existing_month_returns_409(
    client,
    create_user,
    create_room,
    auth_headers,
):
    owner = create_user(email="owner@example.com")
    room = create_room(owner_id=owner.id, name="M102A")
    headers = auth_headers(owner.email)

    jan_response = client.post(
        "/api/v1/meter-readings",
        json=_meter_reading_payload(room.id, month="2026-01"),
        headers=headers,
    )
    feb_response = client.post(
        "/api/v1/meter-readings",
        json=_meter_reading_payload(room.id, month="2026-02"),
        headers=headers,
    )
    feb_id = feb_response.json()["id"]

    update_response = client.put(
        f"/api/v1/meter-readings/{feb_id}",
        json={"month": "2026-01"},
        headers=headers,
    )

    assert jan_response.status_code == 201
    assert feb_response.status_code == 201
    assert update_response.status_code == 409
    assert update_response.json() == {
        "detail": "Meter reading already exists for this room and month."
    }


def test_invalid_meter_reading_values_return_422(
    client,
    create_user,
    create_room,
    auth_headers,
):
    owner = create_user(email="owner@example.com")
    room = create_room(owner_id=owner.id, name="M103")

    response = client.post(
        "/api/v1/meter-readings",
        json=_meter_reading_payload(
            room.id,
            current_electric="99.99",
        ),
        headers=auth_headers(owner.email),
    )

    assert response.status_code == 422


def test_cross_owner_meter_reading_access_is_blocked(
    client,
    create_user,
    create_room,
    auth_headers,
):
    owner_a = create_user(email="owner-a@example.com")
    owner_b = create_user(email="owner-b@example.com")
    room = create_room(owner_id=owner_a.id, name="M104")
    owner_a_headers = auth_headers(owner_a.email)
    owner_b_headers = auth_headers(owner_b.email)
    create_response = client.post(
        "/api/v1/meter-readings",
        json=_meter_reading_payload(room.id),
        headers=owner_a_headers,
    )
    reading_id = create_response.json()["id"]

    list_response = client.get("/api/v1/meter-readings", headers=owner_b_headers)
    room_list_response = client.get(
        f"/api/v1/meter-readings/room/{room.id}",
        headers=owner_b_headers,
    )
    get_response = client.get(
        f"/api/v1/meter-readings/{reading_id}",
        headers=owner_b_headers,
    )
    update_response = client.put(
        f"/api/v1/meter-readings/{reading_id}",
        json={"current_electric": "160.00"},
        headers=owner_b_headers,
    )
    delete_response = client.delete(
        f"/api/v1/meter-readings/{reading_id}",
        headers=owner_b_headers,
    )
    create_for_other_owner_room_response = client.post(
        "/api/v1/meter-readings",
        json=_meter_reading_payload(room.id, month="2026-02"),
        headers=owner_b_headers,
    )

    assert create_response.status_code == 201
    assert list_response.status_code == 200
    assert list_response.json() == []
    assert room_list_response.status_code == 404
    assert get_response.status_code == 404
    assert update_response.status_code == 404
    assert delete_response.status_code == 404
    assert create_for_other_owner_room_response.status_code == 404


def test_meter_reading_get_and_list_behavior(
    client,
    create_user,
    create_room,
    auth_headers,
):
    owner = create_user(email="owner@example.com")
    room_a = create_room(owner_id=owner.id, name="M105")
    room_b = create_room(owner_id=owner.id, name="M106")
    headers = auth_headers(owner.email)

    january_response = client.post(
        "/api/v1/meter-readings",
        json=_meter_reading_payload(room_a.id, month="2026-01"),
        headers=headers,
    )
    february_response = client.post(
        "/api/v1/meter-readings",
        json=_meter_reading_payload(room_a.id, month="2026-02"),
        headers=headers,
    )
    other_room_response = client.post(
        "/api/v1/meter-readings",
        json=_meter_reading_payload(room_b.id, month="2026-01"),
        headers=headers,
    )
    reading_id = january_response.json()["id"]

    get_response = client.get(f"/api/v1/meter-readings/{reading_id}", headers=headers)
    list_response = client.get("/api/v1/meter-readings", headers=headers)
    room_list_response = client.get(
        f"/api/v1/meter-readings/room/{room_a.id}",
        headers=headers,
    )

    assert january_response.status_code == 201
    assert february_response.status_code == 201
    assert other_room_response.status_code == 201
    assert get_response.status_code == 200
    assert get_response.json()["id"] == reading_id
    assert list_response.status_code == 200
    assert len(list_response.json()) == 3
    assert room_list_response.status_code == 200
    assert [reading["month"] for reading in room_list_response.json()] == [
        "2026-02",
        "2026-01",
    ]


def test_meter_reading_update_and_delete_behavior(
    client,
    create_user,
    create_room,
    auth_headers,
):
    owner = create_user(email="owner@example.com")
    room = create_room(owner_id=owner.id, name="M107")
    headers = auth_headers(owner.email)
    create_response = client.post(
        "/api/v1/meter-readings",
        json=_meter_reading_payload(room.id),
        headers=headers,
    )
    reading_id = create_response.json()["id"]

    update_response = client.put(
        f"/api/v1/meter-readings/{reading_id}",
        json={"current_electric": "175.00"},
        headers=headers,
    )
    delete_response = client.delete(
        f"/api/v1/meter-readings/{reading_id}",
        headers=headers,
    )
    get_response = client.get(f"/api/v1/meter-readings/{reading_id}", headers=headers)

    assert create_response.status_code == 201
    assert update_response.status_code == 200
    assert update_response.json()["current_electric"] == "175.00"
    assert delete_response.status_code == 204
    assert get_response.status_code == 404


def test_delete_meter_reading_referenced_by_invoice_returns_409(
    client,
    create_user,
    create_room,
    create_contract,
    auth_headers,
    db_session_factory,
):
    owner = create_user(email="owner@example.com")
    tenant = create_user(email="tenant@example.com", role=UserRole.TENANT)
    room = create_room(owner_id=owner.id, name="M108")
    contract = create_contract(room_id=room.id, tenant_id=tenant.id)
    headers = auth_headers(owner.email)
    create_response = client.post(
        "/api/v1/meter-readings",
        json=_meter_reading_payload(room.id),
        headers=headers,
    )
    reading_id = create_response.json()["id"]
    with db_session_factory() as db:
        invoice = Invoice(
            room_id=room.id,
            contract_id=contract.id,
            meter_reading_id=reading_id,
            invoice_number=f"INV-MR-{reading_id}",
            period_start=date(2026, 1, 1),
            period_end=date(2026, 1, 31),
            tenant_id_snapshot=tenant.id,
            room_name_snapshot=room.name,
            tenant_name_snapshot=tenant.full_name,
            tenant_phone_snapshot=tenant.phone or "",
            tenant_email_snapshot=tenant.email,
            subtotal_amount=Decimal("3500000.00"),
            total_amount=Decimal("3500000.00"),
        )
        db.add(invoice)
        db.commit()

    response = client.delete(f"/api/v1/meter-readings/{reading_id}", headers=headers)

    assert create_response.status_code == 201
    assert response.status_code == 409
    assert response.json() == {
        "detail": "Meter reading cannot be deleted because it is referenced by an invoice."
    }
