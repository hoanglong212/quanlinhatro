from datetime import date
from decimal import Decimal

from sqlalchemy.exc import IntegrityError

from app.models.invoice import Invoice
from app.models.meter_reading import MeterReading
from app.models.enums import ContractStatus, UserRole
from app.services.db_errors import (
    is_active_contract_conflict_error,
    is_contract_delete_conflict_error,
)


def _contract_payload(room_id: int, tenant_id: int, **overrides):
    payload = {
        "room_id": room_id,
        "tenant_id": tenant_id,
        "start_date": "2026-01-01",
        "end_date": None,
        "status": ContractStatus.ACTIVE.value,
        "monthly_rent": "3500000.00",
        "deposit_amount": "1000000.00",
        "electricity_unit_price": "3500.00",
        "water_unit_price": "15000.00",
        "note": None,
    }
    payload.update(overrides)
    return payload


def test_create_contract_happy_path(client, create_user, create_room, auth_headers):
    owner = create_user(email="owner@example.com")
    tenant = create_user(
        email="tenant@example.com",
        role=UserRole.TENANT,
        full_name="Tenant One",
        phone="0987654321",
    )
    room = create_room(owner_id=owner.id, name="A101")

    response = client.post(
        "/api/v1/contracts",
        json=_contract_payload(room.id, tenant.id),
        headers=auth_headers(owner.email),
    )

    assert response.status_code == 201
    body = response.json()
    assert body["room_id"] == room.id
    assert body["tenant_id"] == tenant.id
    assert body["tenant_name"] == "Tenant One"
    assert body["tenant_phone"] == "0987654321"
    assert body["tenant_email"] == "tenant@example.com"
    assert body["status"] == ContractStatus.ACTIVE.value


def test_create_contract_auto_creates_tenant_when_tenant_id_missing(
    client,
    create_user,
    create_room,
    auth_headers,
):
    owner = create_user(email="owner@example.com")
    room = create_room(owner_id=owner.id, name="A102")

    payload = _contract_payload(room.id, 1)
    payload["tenant_id"] = None
    payload["tenant_name"] = "Tenant Auto"
    payload["tenant_phone"] = "0900000000"
    payload["tenant_email"] = "tenant-auto@example.com"

    response = client.post("/api/v1/contracts", json=payload, headers=auth_headers(owner.email))

    assert response.status_code == 201
    body = response.json()
    assert body["tenant_name"] == "Tenant Auto"
    assert body["tenant_phone"] == "0900000000"
    assert body["tenant_email"] == "tenant-auto@example.com"


def test_create_contract_reuses_existing_tenant_email_when_tenant_id_missing(
    client,
    create_user,
    create_room,
    auth_headers,
):
    owner = create_user(email="owner@example.com")
    tenant = create_user(
        email="tenant-existing@example.com",
        role=UserRole.TENANT,
        full_name="Existing Tenant",
        phone="0911111111",
    )
    room = create_room(owner_id=owner.id, name="A103")

    payload = _contract_payload(room.id, 1)
    payload["tenant_id"] = None
    payload["tenant_name"] = "Ignored Tenant Name"
    payload["tenant_phone"] = "0999999999"
    payload["tenant_email"] = tenant.email

    response = client.post("/api/v1/contracts", json=payload, headers=auth_headers(owner.email))

    assert response.status_code == 201
    body = response.json()
    assert body["tenant_id"] == tenant.id
    assert body["tenant_name"] == "Existing Tenant"
    assert body["tenant_phone"] == "0911111111"
    assert body["tenant_email"] == tenant.email


def test_create_contract_returns_409_when_auto_tenant_email_belongs_to_owner(
    client,
    create_user,
    create_room,
    auth_headers,
):
    owner = create_user(email="owner@example.com")
    room = create_room(owner_id=owner.id, name="A104")

    payload = _contract_payload(room.id, 1)
    payload["tenant_id"] = None
    payload["tenant_name"] = "Tenant With Owner Email"
    payload["tenant_phone"] = "0922222222"
    payload["tenant_email"] = owner.email

    response = client.post("/api/v1/contracts", json=payload, headers=auth_headers(owner.email))

    assert response.status_code == 409
    assert response.json() == {"detail": "Tenant email already exists."}


def test_unauthenticated_access_to_contract_endpoints_returns_401(client):
    payload = _contract_payload(1, 1)
    requests = [
        ("post", "/api/v1/contracts", payload),
        ("get", "/api/v1/contracts", None),
        ("get", "/api/v1/contracts/1", None),
        ("put", "/api/v1/contracts/1", {"status": ContractStatus.ENDED.value}),
        ("delete", "/api/v1/contracts/1", None),
    ]

    for method, url, json_payload in requests:
        response = client.request(method.upper(), url, json=json_payload)

        assert response.status_code == 401
        assert response.json() == {"detail": "Could not validate credentials."}


def test_tenant_access_to_contract_endpoints_returns_403(client, create_user, auth_headers):
    tenant = create_user(email="tenant@example.com", role=UserRole.TENANT)
    headers = auth_headers(tenant.email)
    payload = _contract_payload(1, tenant.id)
    requests = [
        ("post", "/api/v1/contracts", payload),
        ("get", "/api/v1/contracts", None),
        ("get", "/api/v1/contracts/1", None),
        ("put", "/api/v1/contracts/1", {"status": ContractStatus.ENDED.value}),
        ("delete", "/api/v1/contracts/1", None),
    ]

    for method, url, json_payload in requests:
        response = client.request(method.upper(), url, json=json_payload, headers=headers)

        assert response.status_code == 403
        assert response.json() == {"detail": "Not enough permissions."}


def test_create_contract_returns_404_when_tenant_id_not_found(
    client,
    create_user,
    create_room,
    auth_headers,
):
    owner = create_user(email="owner@example.com")
    room = create_room(owner_id=owner.id, name="A102")

    response = client.post(
        "/api/v1/contracts",
        json=_contract_payload(room.id, 9999),
        headers=auth_headers(owner.email),
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Tenant not found."}


def test_create_contract_returns_404_when_room_id_not_found(
    client,
    create_user,
    auth_headers,
):
    owner = create_user(email="owner@example.com")
    tenant = create_user(email="tenant@example.com", role=UserRole.TENANT)

    response = client.post(
        "/api/v1/contracts",
        json=_contract_payload(9999, tenant.id),
        headers=auth_headers(owner.email),
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Room not found."}


def test_cannot_create_active_contract_if_room_already_has_one(
    client,
    create_user,
    create_room,
    create_contract,
    auth_headers,
):
    owner = create_user(email="owner@example.com")
    existing_tenant = create_user(email="tenant-a@example.com", role=UserRole.TENANT)
    new_tenant = create_user(email="tenant-b@example.com", role=UserRole.TENANT)
    room = create_room(owner_id=owner.id, name="B201")
    create_contract(room_id=room.id, tenant_id=existing_tenant.id)

    response = client.post(
        "/api/v1/contracts",
        json=_contract_payload(room.id, new_tenant.id),
        headers=auth_headers(owner.email),
    )

    assert response.status_code == 409
    assert response.json() == {"detail": "Room already has an active contract."}


def test_update_non_active_contract_to_active_conflicts_when_room_has_active_contract(
    client,
    create_user,
    create_room,
    create_contract,
    auth_headers,
):
    owner = create_user(email="owner@example.com")
    tenant_a = create_user(email="tenant-a@example.com", role=UserRole.TENANT)
    tenant_b = create_user(email="tenant-b@example.com", role=UserRole.TENANT)
    room = create_room(owner_id=owner.id, name="B202")
    ended_contract = create_contract(
        room_id=room.id,
        tenant_id=tenant_a.id,
        status=ContractStatus.ENDED,
    )
    create_contract(room_id=room.id, tenant_id=tenant_b.id, status=ContractStatus.ACTIVE)

    response = client.put(
        f"/api/v1/contracts/{ended_contract.id}",
        json={"status": ContractStatus.ACTIVE.value},
        headers=auth_headers(owner.email),
    )

    assert response.status_code == 409
    assert response.json() == {"detail": "Room already has an active contract."}


def test_non_active_contract_cannot_transition_back_to_active(
    client,
    create_user,
    create_room,
    create_contract,
    auth_headers,
):
    owner = create_user(email="owner@example.com")
    tenant = create_user(email="tenant@example.com", role=UserRole.TENANT)
    room = create_room(owner_id=owner.id, name="B203")
    ended_contract = create_contract(
        room_id=room.id,
        tenant_id=tenant.id,
        status=ContractStatus.ENDED,
    )

    response = client.put(
        f"/api/v1/contracts/{ended_contract.id}",
        json={"status": ContractStatus.ACTIVE.value},
        headers=auth_headers(owner.email),
    )

    assert response.status_code == 422
    assert response.json() == {
        "detail": "Contract status cannot transition back to active."
    }


def test_owner_cannot_manage_another_owners_contract(
    client,
    create_user,
    create_room,
    create_contract,
    auth_headers,
):
    owner_a = create_user(email="owner-a@example.com")
    owner_b = create_user(email="owner-b@example.com")
    tenant = create_user(email="tenant@example.com", role=UserRole.TENANT)
    room = create_room(owner_id=owner_a.id, name="C301")
    contract = create_contract(room_id=room.id, tenant_id=tenant.id)
    owner_b_headers = auth_headers(owner_b.email)

    list_response = client.get("/api/v1/contracts", headers=owner_b_headers)
    get_response = client.get(f"/api/v1/contracts/{contract.id}", headers=owner_b_headers)
    update_response = client.put(
        f"/api/v1/contracts/{contract.id}",
        json={"status": ContractStatus.ENDED.value},
        headers=owner_b_headers,
    )
    delete_response = client.delete(
        f"/api/v1/contracts/{contract.id}",
        headers=owner_b_headers,
    )
    create_response = client.post(
        "/api/v1/contracts",
        json=_contract_payload(room.id, tenant.id, status=ContractStatus.ENDED.value),
        headers=owner_b_headers,
    )

    assert list_response.status_code == 200
    assert list_response.json() == []
    assert get_response.status_code == 404
    assert update_response.status_code == 404
    assert delete_response.status_code == 404
    assert create_response.status_code == 404
    assert create_response.json() == {"detail": "Room not found."}


def test_contract_creation_requires_tenant_role(client, create_user, create_room, auth_headers):
    owner = create_user(email="owner@example.com")
    not_a_tenant = create_user(email="not-a-tenant@example.com", role=UserRole.OWNER)
    room = create_room(owner_id=owner.id, name="D401")

    response = client.post(
        "/api/v1/contracts",
        json=_contract_payload(room.id, not_a_tenant.id),
        headers=auth_headers(owner.email),
    )

    assert response.status_code == 422
    assert response.json() == {"detail": "Tenant user must have tenant role."}


def test_delete_contract_referenced_by_invoice_returns_409(
    client,
    create_user,
    create_room,
    create_contract,
    auth_headers,
    db_session_factory,
):
    owner = create_user(email="owner@example.com")
    tenant = create_user(email="tenant@example.com", role=UserRole.TENANT)
    room = create_room(owner_id=owner.id, name="E502")
    contract = create_contract(room_id=room.id, tenant_id=tenant.id)
    with db_session_factory() as db:
        invoice = Invoice(
            room_id=room.id,
            contract_id=contract.id,
            invoice_number=f"INV-{contract.id}",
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

    response = client.delete(
        f"/api/v1/contracts/{contract.id}",
        headers=auth_headers(owner.email),
    )

    assert response.status_code == 409
    assert response.json() == {
        "detail": "Contract cannot be deleted because it has related records."
    }


def test_delete_contract_referenced_by_meter_reading_returns_409(
    client,
    create_user,
    create_room,
    create_contract,
    auth_headers,
    db_session_factory,
):
    owner = create_user(email="owner@example.com")
    tenant = create_user(email="tenant@example.com", role=UserRole.TENANT)
    room = create_room(owner_id=owner.id, name="E503")
    contract = create_contract(room_id=room.id, tenant_id=tenant.id)
    with db_session_factory() as db:
        meter_reading = MeterReading(
            room_id=room.id,
            contract_id=contract.id,
            period_start=date(2026, 1, 1),
            period_end=date(2026, 1, 31),
        )
        db.add(meter_reading)
        db.commit()

    response = client.delete(
        f"/api/v1/contracts/{contract.id}",
        headers=auth_headers(owner.email),
    )

    assert response.status_code == 409
    assert response.json() == {
        "detail": "Contract cannot be deleted because it has related records."
    }


def test_contract_update_and_delete_behavior(client, create_user, create_room, auth_headers):
    owner = create_user(email="owner@example.com")
    tenant = create_user(email="tenant@example.com", role=UserRole.TENANT)
    room = create_room(owner_id=owner.id, name="E501")
    headers = auth_headers(owner.email)

    create_response = client.post(
        "/api/v1/contracts",
        json=_contract_payload(room.id, tenant.id),
        headers=headers,
    )
    assert create_response.status_code == 201
    contract_id = create_response.json()["id"]

    update_response = client.put(
        f"/api/v1/contracts/{contract_id}",
        json={"status": ContractStatus.ENDED.value, "end_date": "2026-03-31"},
        headers=headers,
    )
    delete_response = client.delete(f"/api/v1/contracts/{contract_id}", headers=headers)
    get_response = client.get(f"/api/v1/contracts/{contract_id}", headers=headers)

    assert update_response.status_code == 200
    assert update_response.json()["status"] == ContractStatus.ENDED.value
    assert update_response.json()["end_date"] == "2026-03-31"
    assert delete_response.status_code == 204
    assert get_response.status_code == 404


def test_unknown_integrity_errors_are_not_labeled_as_contract_conflicts():
    unknown_error = IntegrityError(
        "statement",
        {},
        Exception("database is locked"),
    )

    assert not is_active_contract_conflict_error(unknown_error)
    assert not is_contract_delete_conflict_error(unknown_error)
