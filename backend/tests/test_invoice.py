from datetime import date
from decimal import Decimal

from app.core.security import get_password_hash
from app.models.contract import Contract
from app.models.enums import InvoiceItemType, PaymentStatus, UserRole
from app.models.user import User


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


def _generate_invoice_payload(room_id: int, **overrides):
    payload = {
        "room_id": room_id,
        "month": "2026-01",
    }
    payload.update(overrides)
    return payload


def _prepare_invoice_dependencies(
    client,
    create_user,
    create_room,
    create_contract,
    auth_headers,
    *,
    owner_email: str = "owner@example.com",
    tenant_email: str = "tenant@example.com",
):
    owner = create_user(email=owner_email)
    tenant = create_user(
        email=tenant_email,
        role=UserRole.TENANT,
        full_name="Tenant One",
        phone="0987654321",
    )
    room = create_room(owner_id=owner.id, name="I101")
    contract = create_contract(room_id=room.id, tenant_id=tenant.id)
    headers = auth_headers(owner.email)
    meter_reading_response = client.post(
        "/api/v1/meter-readings",
        json=_meter_reading_payload(room.id),
        headers=headers,
    )
    assert meter_reading_response.status_code == 201
    return owner, tenant, room, contract, meter_reading_response.json(), headers


def test_generate_invoice_happy_path(
    client,
    create_user,
    create_room,
    create_contract,
    auth_headers,
):
    _, _, room, contract, meter_reading, headers = _prepare_invoice_dependencies(
        client,
        create_user,
        create_room,
        create_contract,
        auth_headers,
    )

    response = client.post(
        "/api/v1/invoices/generate",
        json=_generate_invoice_payload(room.id),
        headers=headers,
    )

    assert response.status_code == 201
    body = response.json()
    assert body["room_id"] == room.id
    assert body["contract_id"] == contract.id
    assert body["meter_reading_id"] == meter_reading["id"]
    assert body["payment_status"] == PaymentStatus.UNPAID.value
    assert body["public_token"]
    assert body["total_amount"] == "3825000.00"
    assert [item["item_type"] for item in body["items"]] == [
        InvoiceItemType.ROOM_RENT.value,
        InvoiceItemType.ELECTRICITY.value,
        InvoiceItemType.WATER.value,
    ]


def test_tenant_cannot_access_owner_invoice_endpoints(client, create_user, auth_headers):
    tenant = create_user(email="tenant@example.com", role=UserRole.TENANT)
    headers = auth_headers(tenant.email)
    requests = [
        ("post", "/api/v1/invoices/generate", _generate_invoice_payload(1)),
        ("get", "/api/v1/invoices", None),
        ("get", "/api/v1/invoices/1", None),
    ]

    for method, url, json_payload in requests:
        response = client.request(method.upper(), url, json=json_payload, headers=headers)

        assert response.status_code == 403
        assert response.json() == {"detail": "Not enough permissions."}


def test_generate_invoice_duplicate_month_returns_409(
    client,
    create_user,
    create_room,
    create_contract,
    auth_headers,
):
    _, _, room, _, _, headers = _prepare_invoice_dependencies(
        client,
        create_user,
        create_room,
        create_contract,
        auth_headers,
    )
    payload = _generate_invoice_payload(room.id)

    first_response = client.post("/api/v1/invoices/generate", json=payload, headers=headers)
    second_response = client.post("/api/v1/invoices/generate", json=payload, headers=headers)

    assert first_response.status_code == 201
    assert second_response.status_code == 409
    assert second_response.json() == {
        "detail": "Invoice already exists for this room and month."
    }


def test_invoice_uses_contract_valid_for_billing_period_not_status(
    client,
    create_user,
    create_room,
    auth_headers,
    db_session_factory,
):
    owner = create_user(email="owner@example.com")
    room = create_room(owner_id=owner.id, name="I102")
    headers = auth_headers(owner.email)
    with db_session_factory() as db:
        tenant = User(
            full_name="Historical Tenant",
            email="historical-tenant@example.com",
            phone="0987654321",
            password_hash=get_password_hash("secret123"),
            role=UserRole.TENANT,
        )
        db.add(tenant)
        db.flush()
        contract = Contract(
            room_id=room.id,
            tenant_id=tenant.id,
            tenant_name=tenant.full_name,
            tenant_phone=tenant.phone,
            tenant_email=tenant.email,
            start_date=date(2026, 1, 1),
            end_date=date(2026, 1, 31),
            status="ended",
            monthly_rent=Decimal("4100000.00"),
            deposit_amount=Decimal("1000000.00"),
            electricity_unit_price=Decimal("4000.00"),
            water_unit_price=Decimal("20000.00"),
        )
        db.add(contract)
        db.commit()
        contract_id = contract.id
    meter_response = client.post(
        "/api/v1/meter-readings",
        json=_meter_reading_payload(room.id),
        headers=headers,
    )

    response = client.post(
        "/api/v1/invoices/generate",
        json=_generate_invoice_payload(room.id),
        headers=headers,
    )

    assert meter_response.status_code == 201
    assert response.status_code == 201
    body = response.json()
    assert body["contract_id"] == contract_id
    assert body["tenant_name_snapshot"] == "Historical Tenant"
    assert body["total_amount"] == "4500000.00"


def test_invoice_returns_404_when_no_contract_matches_billing_period(
    client,
    create_user,
    create_room,
    create_contract,
    auth_headers,
):
    owner = create_user(email="owner@example.com")
    tenant = create_user(email="tenant@example.com", role=UserRole.TENANT)
    room = create_room(owner_id=owner.id, name="I103")
    create_contract(room_id=room.id, tenant_id=tenant.id)
    headers = auth_headers(owner.email)
    meter_response = client.post(
        "/api/v1/meter-readings",
        json=_meter_reading_payload(room.id, month="2025-12"),
        headers=headers,
    )

    response = client.post(
        "/api/v1/invoices/generate",
        json=_generate_invoice_payload(room.id, month="2025-12"),
        headers=headers,
    )

    assert meter_response.status_code == 201
    assert response.status_code == 404
    assert response.json() == {
        "detail": "Active contract not found for this billing period"
    }


def test_invoice_cross_owner_access_isolated(
    client,
    create_user,
    create_room,
    create_contract,
    auth_headers,
):
    _, _, room, _, _, owner_a_headers = _prepare_invoice_dependencies(
        client,
        create_user,
        create_room,
        create_contract,
        auth_headers,
        owner_email="owner-a@example.com",
        tenant_email="tenant-a@example.com",
    )
    owner_b = create_user(email="owner-b@example.com")
    owner_b_headers = auth_headers(owner_b.email)
    generate_response = client.post(
        "/api/v1/invoices/generate",
        json=_generate_invoice_payload(room.id),
        headers=owner_a_headers,
    )
    invoice_id = generate_response.json()["id"]

    list_response = client.get("/api/v1/invoices", headers=owner_b_headers)
    get_response = client.get(f"/api/v1/invoices/{invoice_id}", headers=owner_b_headers)
    generate_for_other_owner_response = client.post(
        "/api/v1/invoices/generate",
        json=_generate_invoice_payload(room.id, month="2026-02"),
        headers=owner_b_headers,
    )

    assert generate_response.status_code == 201
    assert list_response.status_code == 200
    assert list_response.json() == []
    assert get_response.status_code == 404
    assert generate_for_other_owner_response.status_code == 404


def test_invoice_billed_snapshot_correctness(
    client,
    create_user,
    create_room,
    create_contract,
    auth_headers,
):
    _, tenant, room, _, _, headers = _prepare_invoice_dependencies(
        client,
        create_user,
        create_room,
        create_contract,
        auth_headers,
    )

    response = client.post(
        "/api/v1/invoices/generate",
        json=_generate_invoice_payload(room.id),
        headers=headers,
    )

    assert response.status_code == 201
    body = response.json()
    assert body["room_name_snapshot"] == room.name
    assert body["tenant_name_snapshot"] == tenant.full_name
    assert body["tenant_phone_snapshot"] == tenant.phone
    assert body["tenant_email_snapshot"] == tenant.email
    assert body["electricity_previous_value"] == "100.00"
    assert body["electricity_current_value"] == "150.00"
    assert body["electricity_usage"] == "50.00"
    assert body["water_previous_value"] == "20.00"
    assert body["water_current_value"] == "30.00"
    assert body["water_usage"] == "10.00"

    items_by_type = {item["item_type"]: item for item in body["items"]}
    rent = items_by_type[InvoiceItemType.ROOM_RENT.value]
    electricity = items_by_type[InvoiceItemType.ELECTRICITY.value]
    water = items_by_type[InvoiceItemType.WATER.value]
    assert rent["quantity"] == "1.00"
    assert rent["unit_price"] == "3500000.00"
    assert rent["line_total"] == "3500000.00"
    assert electricity["quantity"] == "50.00"
    assert electricity["unit_price"] == "3500.00"
    assert electricity["line_total"] == "175000.00"
    assert water["quantity"] == "10.00"
    assert water["unit_price"] == "15000.00"
    assert water["line_total"] == "150000.00"


def test_public_invoice_fetch_by_token(
    client,
    create_user,
    create_room,
    create_contract,
    auth_headers,
):
    _, _, room, _, _, headers = _prepare_invoice_dependencies(
        client,
        create_user,
        create_room,
        create_contract,
        auth_headers,
    )
    generate_response = client.post(
        "/api/v1/invoices/generate",
        json=_generate_invoice_payload(room.id),
        headers=headers,
    )
    public_token = generate_response.json()["public_token"]

    response = client.get(f"/api/v1/invoices/public/{public_token}")

    assert generate_response.status_code == 201
    assert response.status_code == 200
    assert response.json()["id"] == generate_response.json()["id"]
    assert response.json()["public_token"] == public_token
