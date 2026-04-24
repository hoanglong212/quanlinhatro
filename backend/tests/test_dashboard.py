from datetime import date
from decimal import Decimal

from app.models.enums import InvoiceItemType, PaymentStatus, UserRole
from app.models.invoice import Invoice
from app.models.invoice_item import InvoiceItem


def _create_invoice(
    db_session_factory,
    *,
    room,
    contract,
    invoice_number: str,
    total_amount: Decimal,
    payment_status: PaymentStatus,
    period_start: date = date(2026, 1, 1),
    period_end: date = date(2026, 1, 31),
) -> Invoice:
    with db_session_factory() as db:
        invoice = Invoice(
            room_id=room.id,
            contract_id=contract.id,
            tenant_id_snapshot=contract.tenant_id,
            invoice_number=invoice_number,
            period_start=period_start,
            period_end=period_end,
            payment_status=payment_status,
            room_name_snapshot=room.name,
            tenant_name_snapshot=contract.tenant_name,
            tenant_phone_snapshot=contract.tenant_phone or "",
            tenant_email_snapshot=contract.tenant_email,
            subtotal_amount=Decimal("0.00"),
            total_amount=Decimal("0.00"),
            items=[
                InvoiceItem(
                    item_type=InvoiceItemType.OTHER,
                    description="Dashboard test item",
                    quantity=Decimal("1.00"),
                    unit=None,
                    unit_price=total_amount,
                    line_total=total_amount,
                    sort_order=1,
                )
            ],
        )
        db.add(invoice)
        db.commit()
        db.refresh(invoice)
        db.expunge(invoice)
        return invoice


def test_dashboard_summary_aggregates_owner_month_data(
    client,
    create_user,
    create_room,
    create_contract,
    auth_headers,
    db_session_factory,
):
    owner = create_user(email="owner@example.com")
    tenant = create_user(email="tenant@example.com", role=UserRole.TENANT)
    room_a = create_room(owner_id=owner.id, name="D101")
    room_b = create_room(owner_id=owner.id, name="D102")
    room_c = create_room(owner_id=owner.id, name="D103")
    room_d = create_room(owner_id=owner.id, name="D104")
    contract_a = create_contract(room_id=room_a.id, tenant_id=tenant.id)
    contract_b = create_contract(room_id=room_b.id, tenant_id=tenant.id)
    contract_c = create_contract(room_id=room_c.id, tenant_id=tenant.id)
    contract_d = create_contract(room_id=room_d.id, tenant_id=tenant.id)
    _create_invoice(
        db_session_factory,
        room=room_a,
        contract=contract_a,
        invoice_number="INV-D101-202601",
        total_amount=Decimal("100.00"),
        payment_status=PaymentStatus.UNPAID,
    )
    _create_invoice(
        db_session_factory,
        room=room_b,
        contract=contract_b,
        invoice_number="INV-D102-202601",
        total_amount=Decimal("200.00"),
        payment_status=PaymentStatus.PENDING_CONFIRMATION,
    )
    _create_invoice(
        db_session_factory,
        room=room_c,
        contract=contract_c,
        invoice_number="INV-D103-202601",
        total_amount=Decimal("300.00"),
        payment_status=PaymentStatus.PAID,
    )
    _create_invoice(
        db_session_factory,
        room=room_d,
        contract=contract_d,
        invoice_number="INV-D104-202602",
        total_amount=Decimal("400.00"),
        payment_status=PaymentStatus.PAID,
        period_start=date(2026, 2, 1),
        period_end=date(2026, 2, 28),
    )

    response = client.get(
        "/api/v1/dashboard/summary?month=2026-01",
        headers=auth_headers(owner.email),
    )

    assert response.status_code == 200
    assert response.json() == {
        "total_invoices": 3,
        "total_amount": "600.00",
        "paid_amount": "300.00",
        "unpaid_amount": "100.00",
        "pending_count": 1,
        "paid_count": 1,
        "unpaid_count": 1,
    }


def test_dashboard_summary_is_owner_isolated(
    client,
    create_user,
    create_room,
    create_contract,
    auth_headers,
    db_session_factory,
):
    owner_a = create_user(email="owner-a@example.com")
    owner_b = create_user(email="owner-b@example.com")
    tenant = create_user(email="tenant@example.com", role=UserRole.TENANT)
    room_a = create_room(owner_id=owner_a.id, name="D201")
    room_b = create_room(owner_id=owner_b.id, name="D202")
    contract_a = create_contract(room_id=room_a.id, tenant_id=tenant.id)
    contract_b = create_contract(room_id=room_b.id, tenant_id=tenant.id)
    _create_invoice(
        db_session_factory,
        room=room_a,
        contract=contract_a,
        invoice_number="INV-D201-202601",
        total_amount=Decimal("100.00"),
        payment_status=PaymentStatus.PAID,
    )
    _create_invoice(
        db_session_factory,
        room=room_b,
        contract=contract_b,
        invoice_number="INV-D202-202601",
        total_amount=Decimal("900.00"),
        payment_status=PaymentStatus.UNPAID,
    )

    response = client.get(
        "/api/v1/dashboard/summary?month=2026-01",
        headers=auth_headers(owner_a.email),
    )

    assert response.status_code == 200
    assert response.json() == {
        "total_invoices": 1,
        "total_amount": "100.00",
        "paid_amount": "100.00",
        "unpaid_amount": "0.00",
        "pending_count": 0,
        "paid_count": 1,
        "unpaid_count": 0,
    }


def test_dashboard_summary_empty_month_returns_zeroes(client, create_user, auth_headers):
    owner = create_user(email="owner@example.com")

    response = client.get(
        "/api/v1/dashboard/summary?month=2026-01",
        headers=auth_headers(owner.email),
    )

    assert response.status_code == 200
    assert response.json() == {
        "total_invoices": 0,
        "total_amount": "0.00",
        "paid_amount": "0.00",
        "unpaid_amount": "0.00",
        "pending_count": 0,
        "paid_count": 0,
        "unpaid_count": 0,
    }


def test_dashboard_summary_invalid_month_returns_422(client, create_user, auth_headers):
    owner = create_user(email="owner@example.com")

    response = client.get(
        "/api/v1/dashboard/summary?month=2026-13",
        headers=auth_headers(owner.email),
    )

    assert response.status_code == 422


def test_tenant_cannot_access_dashboard_summary(client, create_user, auth_headers):
    tenant = create_user(email="tenant@example.com", role=UserRole.TENANT)

    response = client.get(
        "/api/v1/dashboard/summary?month=2026-01",
        headers=auth_headers(tenant.email),
    )

    assert response.status_code == 403
    assert response.json() == {"detail": "Not enough permissions."}

def test_dashboard_summary_requires_auth(client):
    response = client.get("/api/v1/dashboard/summary?month=2026-01")
    assert response.status_code == 401


def test_dashboard_summary_missing_month_returns_422(client, create_user, auth_headers):
    owner = create_user(email="owner@example.com")

    response = client.get(
        "/api/v1/dashboard/summary",
        headers=auth_headers(owner.email),
    )
    assert response.status_code == 422
