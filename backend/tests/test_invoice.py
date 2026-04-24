from datetime import date
from decimal import Decimal
from urllib.parse import parse_qs, urlparse

from app.core.config import settings
from app.core.security import get_password_hash
from app.models.contract import Contract
from app.models.enums import ContractStatus, InvoiceItemType, PaymentStatus, UserRole
from app.models.meter_reading import MeterReading
from app.models.user import User
from app.services.vnpay import _sign_vnpay_params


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


def _configure_vnpay(monkeypatch):
    monkeypatch.setattr(settings, "VNPAY_TMN_CODE", "DEMOV210")
    monkeypatch.setattr(settings, "VNPAY_HASH_SECRET", "test-vnpay-secret")
    monkeypatch.setattr(settings, "VNPAY_PAYMENT_URL", "https://sandbox.vnpayment.vn/paymentv2/vpcpay.html")
    monkeypatch.setattr(settings, "VNPAY_RETURN_URL", "http://testserver/api/v1/invoices/vnpay-return")
    monkeypatch.setattr(settings, "VNPAY_BANK_CODE", "VNPAYQR")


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


def test_unauthenticated_access_to_owner_invoice_endpoints_returns_401(client):
    requests = [
        ("post", "/api/v1/invoices/generate", _generate_invoice_payload(1)),
        ("get", "/api/v1/invoices", None),
        ("get", "/api/v1/invoices/1", None),
    ]

    for method, url, json_payload in requests:
        response = client.request(method.upper(), url, json=json_payload)

        assert response.status_code == 401
        assert response.json() == {"detail": "Could not validate credentials."}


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


def test_invoice_uses_ended_contract_when_it_covers_billing_period(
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
            status=ContractStatus.ENDED,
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


def test_invoice_returns_404_when_no_billable_contract_matches_billing_period(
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
        "detail": "Billable contract not found for this billing period."
    }


def test_cancelled_contract_is_not_billable_for_invoice_generation(
    client,
    create_user,
    create_room,
    auth_headers,
    db_session_factory,
):
    owner = create_user(email="owner@example.com")
    room = create_room(owner_id=owner.id, name="I104")
    headers = auth_headers(owner.email)
    with db_session_factory() as db:
        tenant = User(
            full_name="Cancelled Tenant",
            email="cancelled-tenant@example.com",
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
            status=ContractStatus.CANCELLED,
            monthly_rent=Decimal("3500000.00"),
            deposit_amount=Decimal("1000000.00"),
            electricity_unit_price=Decimal("3500.00"),
            water_unit_price=Decimal("15000.00"),
        )
        db.add(contract)
        db.commit()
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
    assert response.status_code == 404
    assert response.json() == {
        "detail": "Billable contract not found for this billing period."
    }


def test_invoice_generation_returns_404_when_meter_reading_missing_for_month(
    client,
    create_user,
    create_room,
    create_contract,
    auth_headers,
):
    owner = create_user(email="owner@example.com")
    tenant = create_user(email="tenant@example.com", role=UserRole.TENANT)
    room = create_room(owner_id=owner.id, name="I105")
    create_contract(room_id=room.id, tenant_id=tenant.id)
    headers = auth_headers(owner.email)

    response = client.post(
        "/api/v1/invoices/generate",
        json=_generate_invoice_payload(room.id),
        headers=headers,
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Meter reading not found."}


def test_invoice_generation_returns_422_for_invalid_meter_reading_values(
    client,
    create_user,
    create_room,
    create_contract,
    auth_headers,
    db_session_factory,
):
    owner = create_user(email="owner@example.com")
    tenant = create_user(email="tenant@example.com", role=UserRole.TENANT)
    room = create_room(owner_id=owner.id, name="I106")
    create_contract(room_id=room.id, tenant_id=tenant.id)
    headers = auth_headers(owner.email)
    with db_session_factory() as db:
        reading = MeterReading(
            room_id=room.id,
            period_start=date(2026, 1, 1),
            period_end=date(2026, 1, 31),
            electricity_previous_value=Decimal("150.00"),
            electricity_current_value=Decimal("100.00"),
            water_previous_value=Decimal("30.00"),
            water_current_value=Decimal("20.00"),
        )
        db.add(reading)
        db.commit()

    response = client.post(
        "/api/v1/invoices/generate",
        json=_generate_invoice_payload(room.id),
        headers=headers,
    )

    assert response.status_code == 422
    assert response.json() == {"detail": "Meter reading values are invalid."}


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


def test_invoice_payment_flow_correct_transitions(
    client,
    create_user,
    create_room,
    create_contract,
    auth_headers,
):
    _, tenant, room, _, _, owner_headers = _prepare_invoice_dependencies(
        client,
        create_user,
        create_room,
        create_contract,
        auth_headers,
    )
    tenant_headers = auth_headers(tenant.email)
    generate_response = client.post(
        "/api/v1/invoices/generate",
        json=_generate_invoice_payload(room.id),
        headers=owner_headers,
    )
    invoice_id = generate_response.json()["id"]

    mark_response = client.post(
        f"/api/v1/invoices/{invoice_id}/mark-paid",
        headers=tenant_headers,
    )
    confirm_response = client.post(
        f"/api/v1/invoices/{invoice_id}/confirm-payment",
        headers=owner_headers,
    )

    assert generate_response.status_code == 201
    assert generate_response.json()["payment_status"] == PaymentStatus.UNPAID.value
    assert mark_response.status_code == 200
    assert mark_response.json()["payment_status"] == PaymentStatus.PENDING_CONFIRMATION.value
    assert mark_response.json()["payment_marked_at"] is not None
    assert mark_response.json()["paid_at"] is None
    assert confirm_response.status_code == 200
    assert confirm_response.json()["payment_status"] == PaymentStatus.PAID.value
    assert confirm_response.json()["paid_at"] is not None


def test_unauthenticated_access_to_invoice_payment_endpoints_returns_401(client):
    mark_response = client.post("/api/v1/invoices/1/mark-paid")
    confirm_response = client.post("/api/v1/invoices/1/confirm-payment")

    assert mark_response.status_code == 401
    assert mark_response.json() == {"detail": "Could not validate credentials."}
    assert confirm_response.status_code == 401
    assert confirm_response.json() == {"detail": "Could not validate credentials."}


def test_invoice_payment_returns_404_for_nonexistent_invoice_id(client, create_user, auth_headers):
    owner = create_user(email="owner@example.com")
    tenant = create_user(email="tenant@example.com", role=UserRole.TENANT)

    mark_response = client.post(
        "/api/v1/invoices/999999/mark-paid",
        headers=auth_headers(tenant.email),
    )
    confirm_response = client.post(
        "/api/v1/invoices/999999/confirm-payment",
        headers=auth_headers(owner.email),
    )

    assert mark_response.status_code == 404
    assert mark_response.json() == {"detail": "Invoice not found."}
    assert confirm_response.status_code == 404
    assert confirm_response.json() == {"detail": "Invoice not found."}


def test_invoice_payment_invalid_transitions_return_422(
    client,
    create_user,
    create_room,
    create_contract,
    auth_headers,
):
    _, tenant, room, _, _, owner_headers = _prepare_invoice_dependencies(
        client,
        create_user,
        create_room,
        create_contract,
        auth_headers,
    )
    tenant_headers = auth_headers(tenant.email)
    generate_response = client.post(
        "/api/v1/invoices/generate",
        json=_generate_invoice_payload(room.id),
        headers=owner_headers,
    )
    invoice_id = generate_response.json()["id"]

    confirm_unpaid_response = client.post(
        f"/api/v1/invoices/{invoice_id}/confirm-payment",
        headers=owner_headers,
    )
    mark_response = client.post(
        f"/api/v1/invoices/{invoice_id}/mark-paid",
        headers=tenant_headers,
    )
    mark_again_response = client.post(
        f"/api/v1/invoices/{invoice_id}/mark-paid",
        headers=tenant_headers,
    )
    confirm_response = client.post(
        f"/api/v1/invoices/{invoice_id}/confirm-payment",
        headers=owner_headers,
    )
    confirm_paid_again_response = client.post(
        f"/api/v1/invoices/{invoice_id}/confirm-payment",
        headers=owner_headers,
    )
    mark_paid_after_paid_response = client.post(
        f"/api/v1/invoices/{invoice_id}/mark-paid",
        headers=tenant_headers,
    )

    assert generate_response.status_code == 201
    assert confirm_unpaid_response.status_code == 422
    assert confirm_unpaid_response.json() == {
        "detail": "Invalid payment status transition."
    }
    assert mark_response.status_code == 200
    assert mark_again_response.status_code == 422
    assert mark_again_response.json() == {
        "detail": "Invalid payment status transition."
    }
    assert confirm_response.status_code == 200
    assert confirm_paid_again_response.status_code == 422
    assert confirm_paid_again_response.json() == {
        "detail": "Invalid payment status transition."
    }
    assert mark_paid_after_paid_response.status_code == 422
    assert mark_paid_after_paid_response.json() == {
        "detail": "Invalid payment status transition."
    }


def test_invoice_payment_failed_transitions_do_not_mutate_payment_state(
    client,
    create_user,
    create_room,
    create_contract,
    auth_headers,
):
    _, tenant, room, _, _, owner_headers = _prepare_invoice_dependencies(
        client,
        create_user,
        create_room,
        create_contract,
        auth_headers,
    )
    tenant_headers = auth_headers(tenant.email)
    generate_response = client.post(
        "/api/v1/invoices/generate",
        json=_generate_invoice_payload(room.id),
        headers=owner_headers,
    )
    invoice_id = generate_response.json()["id"]

    invalid_confirm_response = client.post(
        f"/api/v1/invoices/{invoice_id}/confirm-payment",
        headers=owner_headers,
    )
    state_after_invalid_confirm = client.get(
        f"/api/v1/invoices/{invoice_id}",
        headers=owner_headers,
    )
    mark_response = client.post(
        f"/api/v1/invoices/{invoice_id}/mark-paid",
        headers=tenant_headers,
    )
    confirm_response = client.post(
        f"/api/v1/invoices/{invoice_id}/confirm-payment",
        headers=owner_headers,
    )
    paid_at_before = confirm_response.json()["paid_at"]
    marked_at_before = confirm_response.json()["payment_marked_at"]
    invalid_mark_paid_again = client.post(
        f"/api/v1/invoices/{invoice_id}/mark-paid",
        headers=tenant_headers,
    )
    state_after_invalid_mark = client.get(
        f"/api/v1/invoices/{invoice_id}",
        headers=owner_headers,
    )

    assert generate_response.status_code == 201
    assert invalid_confirm_response.status_code == 422
    assert state_after_invalid_confirm.status_code == 200
    assert state_after_invalid_confirm.json()["payment_status"] == PaymentStatus.UNPAID.value
    assert state_after_invalid_confirm.json()["payment_marked_at"] is None
    assert state_after_invalid_confirm.json()["paid_at"] is None
    assert mark_response.status_code == 200
    assert confirm_response.status_code == 200
    assert invalid_mark_paid_again.status_code == 422
    assert state_after_invalid_mark.status_code == 200
    assert state_after_invalid_mark.json()["payment_status"] == PaymentStatus.PAID.value
    assert state_after_invalid_mark.json()["paid_at"] == paid_at_before
    assert state_after_invalid_mark.json()["payment_marked_at"] == marked_at_before


def test_invoice_payment_role_violations_return_403(
    client,
    create_user,
    create_room,
    create_contract,
    auth_headers,
):
    _, tenant, room, _, _, owner_headers = _prepare_invoice_dependencies(
        client,
        create_user,
        create_room,
        create_contract,
        auth_headers,
    )
    tenant_headers = auth_headers(tenant.email)
    generate_response = client.post(
        "/api/v1/invoices/generate",
        json=_generate_invoice_payload(room.id),
        headers=owner_headers,
    )
    invoice_id = generate_response.json()["id"]

    owner_mark_response = client.post(
        f"/api/v1/invoices/{invoice_id}/mark-paid",
        headers=owner_headers,
    )
    tenant_confirm_response = client.post(
        f"/api/v1/invoices/{invoice_id}/confirm-payment",
        headers=tenant_headers,
    )

    assert generate_response.status_code == 201
    assert owner_mark_response.status_code == 403
    assert owner_mark_response.json() == {"detail": "Not enough permissions."}
    assert tenant_confirm_response.status_code == 403
    assert tenant_confirm_response.json() == {"detail": "Not enough permissions."}


def test_invoice_payment_ownership_isolation(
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
    other_tenant = create_user(email="tenant-b@example.com", role=UserRole.TENANT)
    other_owner = create_user(email="owner-b@example.com")
    other_tenant_headers = auth_headers(other_tenant.email)
    other_owner_headers = auth_headers(other_owner.email)
    generate_response = client.post(
        "/api/v1/invoices/generate",
        json=_generate_invoice_payload(room.id),
        headers=owner_a_headers,
    )
    invoice_id = generate_response.json()["id"]

    other_tenant_mark_response = client.post(
        f"/api/v1/invoices/{invoice_id}/mark-paid",
        headers=other_tenant_headers,
    )
    other_owner_confirm_response = client.post(
        f"/api/v1/invoices/{invoice_id}/confirm-payment",
        headers=other_owner_headers,
    )

    assert generate_response.status_code == 201
    assert other_tenant_mark_response.status_code == 404
    assert other_tenant_mark_response.json() == {"detail": "Invoice not found."}
    assert other_owner_confirm_response.status_code == 404
    assert other_owner_confirm_response.json() == {"detail": "Invoice not found."}


def test_contract_tenant_change_does_not_transfer_mark_paid_permission(
    client,
    create_user,
    create_room,
    create_contract,
    auth_headers,
    db_session_factory,
):
    _, tenant_a, room, contract, _, owner_headers = _prepare_invoice_dependencies(
        client,
        create_user,
        create_room,
        create_contract,
        auth_headers,
    )
    tenant_b = create_user(email="tenant-b@example.com", role=UserRole.TENANT)
    tenant_a_headers = auth_headers(tenant_a.email)
    tenant_b_headers = auth_headers(tenant_b.email)
    generate_response = client.post(
        "/api/v1/invoices/generate",
        json=_generate_invoice_payload(room.id),
        headers=owner_headers,
    )
    invoice_id = generate_response.json()["id"]
    with db_session_factory() as db:
        contract_row = db.get(Contract, contract.id)
        contract_row.tenant_id = tenant_b.id
        contract_row.tenant_name = tenant_b.full_name
        contract_row.tenant_phone = tenant_b.phone
        contract_row.tenant_email = tenant_b.email
        db.commit()

    tenant_b_mark_response = client.post(
        f"/api/v1/invoices/{invoice_id}/mark-paid",
        headers=tenant_b_headers,
    )
    tenant_a_mark_response = client.post(
        f"/api/v1/invoices/{invoice_id}/mark-paid",
        headers=tenant_a_headers,
    )

    assert generate_response.status_code == 201
    assert tenant_b_mark_response.status_code == 404
    assert tenant_b_mark_response.json() == {"detail": "Invoice not found."}
    assert tenant_a_mark_response.status_code == 200
    assert tenant_a_mark_response.json()["payment_status"] == PaymentStatus.PENDING_CONFIRMATION.value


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


def test_public_invoice_mark_paid_by_token(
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

    response = client.post(f"/api/v1/invoices/public/{public_token}/mark-paid")

    assert generate_response.status_code == 201
    assert response.status_code == 200
    assert response.json()["id"] == generate_response.json()["id"]
    assert response.json()["payment_status"] == PaymentStatus.PENDING_CONFIRMATION.value


def test_public_invoice_mark_paid_invalid_transition_returns_422(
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

    first_response = client.post(f"/api/v1/invoices/public/{public_token}/mark-paid")
    second_response = client.post(f"/api/v1/invoices/public/{public_token}/mark-paid")

    assert generate_response.status_code == 201
    assert first_response.status_code == 200
    assert second_response.status_code == 422
    assert second_response.json() == {"detail": "Invalid payment status transition."}


def test_public_invoice_mark_paid_unknown_token_returns_404(client):
    response = client.post("/api/v1/invoices/public/not-found-token/mark-paid")

    assert response.status_code == 404
    assert response.json() == {"detail": "Invoice not found."}


def test_public_invoice_fetch_by_unknown_token_returns_404(client):
    response = client.get("/api/v1/invoices/public/not-found-token")

    assert response.status_code == 404
    assert response.json() == {"detail": "Invoice not found."}


def test_owner_can_create_vnpay_payment_url(
    client,
    create_user,
    create_room,
    create_contract,
    auth_headers,
    monkeypatch,
):
    _configure_vnpay(monkeypatch)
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
    invoice_id = generate_response.json()["id"]

    response = client.post(f"/api/v1/invoices/{invoice_id}/vnpay-payment", headers=headers)

    assert generate_response.status_code == 201
    assert response.status_code == 200
    body = response.json()
    assert body["payment_url"].startswith("https://sandbox.vnpayment.vn/paymentv2/vpcpay.html?")
    assert body["qr_payload"] == body["payment_url"]
    assert body["amount"] == "3825000.00"
    params = parse_qs(urlparse(body["payment_url"]).query)
    assert params["vnp_TmnCode"] == ["DEMOV210"]
    assert params["vnp_BankCode"] == ["VNPAYQR"]
    assert params["vnp_Amount"] == ["382500000"]
    assert params["vnp_SecureHash"][0]


def test_public_invoice_can_create_vnpay_payment_url(
    client,
    create_user,
    create_room,
    create_contract,
    auth_headers,
    monkeypatch,
):
    _configure_vnpay(monkeypatch)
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

    response = client.post(f"/api/v1/invoices/public/{public_token}/vnpay-payment")

    assert generate_response.status_code == 201
    assert response.status_code == 200
    assert response.json()["amount"] == "3825000.00"
    assert "vnp_SecureHash=" in response.json()["payment_url"]


def test_vnpay_payment_missing_configuration_returns_422(
    client,
    create_user,
    create_room,
    create_contract,
    auth_headers,
    monkeypatch,
):
    monkeypatch.setattr(settings, "VNPAY_TMN_CODE", "")
    monkeypatch.setattr(settings, "VNPAY_HASH_SECRET", "")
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
    invoice_id = generate_response.json()["id"]

    response = client.post(f"/api/v1/invoices/{invoice_id}/vnpay-payment", headers=headers)

    assert generate_response.status_code == 201
    assert response.status_code == 422
    assert response.json() == {"detail": "VNPay payment is not configured."}


def test_vnpay_return_marks_invoice_paid_after_verified_success(
    client,
    create_user,
    create_room,
    create_contract,
    auth_headers,
    monkeypatch,
):
    _configure_vnpay(monkeypatch)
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
    invoice_id = generate_response.json()["id"]
    payment_response = client.post(f"/api/v1/invoices/{invoice_id}/vnpay-payment", headers=headers)
    payment_params = {
        key: values[0]
        for key, values in parse_qs(urlparse(payment_response.json()["payment_url"]).query).items()
    }
    return_params = {
        "vnp_Amount": payment_params["vnp_Amount"],
        "vnp_BankCode": "NCB",
        "vnp_BankTranNo": "VNPAY20260101001",
        "vnp_CardType": "ATM",
        "vnp_OrderInfo": payment_params["vnp_OrderInfo"],
        "vnp_PayDate": "20260101120000",
        "vnp_ResponseCode": "00",
        "vnp_TmnCode": payment_params["vnp_TmnCode"],
        "vnp_TransactionNo": "123456",
        "vnp_TransactionStatus": "00",
        "vnp_TxnRef": payment_params["vnp_TxnRef"],
    }
    return_params["vnp_SecureHash"] = _sign_vnpay_params(return_params)

    response = client.get("/api/v1/invoices/vnpay-return", params=return_params)
    invoice_response = client.get(f"/api/v1/invoices/{invoice_id}", headers=headers)

    assert generate_response.status_code == 201
    assert payment_response.status_code == 200
    assert response.status_code == 200
    assert response.json()["success"] is True
    assert response.json()["payment_status"] == PaymentStatus.PAID.value
    assert invoice_response.json()["payment_status"] == PaymentStatus.PAID.value
    assert invoice_response.json()["paid_at"] is not None


def test_vnpay_return_rejects_invalid_signature(
    client,
    create_user,
    create_room,
    create_contract,
    auth_headers,
    monkeypatch,
):
    _configure_vnpay(monkeypatch)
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
    invoice_id = generate_response.json()["id"]
    payment_response = client.post(f"/api/v1/invoices/{invoice_id}/vnpay-payment", headers=headers)
    payment_params = {
        key: values[0]
        for key, values in parse_qs(urlparse(payment_response.json()["payment_url"]).query).items()
    }

    response = client.get(
        "/api/v1/invoices/vnpay-return",
        params={
            "vnp_Amount": payment_params["vnp_Amount"],
            "vnp_ResponseCode": "00",
            "vnp_TmnCode": payment_params["vnp_TmnCode"],
            "vnp_TransactionStatus": "00",
            "vnp_TxnRef": payment_params["vnp_TxnRef"],
            "vnp_SecureHash": "bad-signature",
        },
    )

    assert generate_response.status_code == 201
    assert payment_response.status_code == 200
    assert response.status_code == 400
    assert response.json() == {"detail": "Invalid VNPay signature."}
