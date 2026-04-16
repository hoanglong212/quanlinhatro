import calendar
from datetime import date, datetime, timezone
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.contract import Contract
from app.models.enums import ContractStatus, InvoiceItemType, PaymentStatus
from app.models.invoice import Invoice
from app.models.invoice_item import InvoiceItem
from app.models.meter_reading import MeterReading
from app.models.room import Room
from app.models.user import User
from app.schemas.invoice import InvoiceGenerateRequest
from app.services.db_errors import is_duplicate_invoice_period_error

MONEY_QUANTUM = Decimal("0.01")
ONE_MONTH = Decimal("1.00")


class InvoiceRoomNotFoundError(Exception):
    pass


class InvoiceBillableContractNotFoundError(Exception):
    pass


class InvoiceMeterReadingNotFoundError(Exception):
    pass


class InvoiceMeterReadingInvalidError(Exception):
    pass


class InvoiceDuplicateMonthError(Exception):
    pass


class InvoicePaymentTransitionError(Exception):
    pass


def _month_range(month: str) -> tuple[date, date]:
    year, month_number = (int(part) for part in month.split("-"))
    last_day = calendar.monthrange(year, month_number)[1]
    return date(year, month_number, 1), date(year, month_number, last_day)


def _money(value: Decimal) -> Decimal:
    return value.quantize(MONEY_QUANTUM)


def _get_owned_room(db: Session, owner: User, room_id: int) -> Room | None:
    statement = select(Room).where(Room.id == room_id, Room.owner_id == owner.id)
    return db.scalar(statement)


def _get_contract_for_period(
    db: Session,
    room_id: int,
    period_start: date,
    period_end: date,
) -> Contract | None:
    # MVP policy: select the contract billable for the requested month.
    # Ended contracts remain billable for months they covered.
    # Cancelled contracts are never billable.
    statement = select(Contract).where(
        Contract.room_id == room_id,
        Contract.status.in_((ContractStatus.ACTIVE, ContractStatus.ENDED)),
        Contract.start_date <= period_end,
        (Contract.end_date.is_(None) | (Contract.end_date >= period_start)),
    ).order_by(Contract.start_date.desc(), Contract.id.desc())
    return db.scalar(statement)


def _get_meter_reading(
    db: Session,
    room_id: int,
    period_start: date,
    period_end: date,
) -> MeterReading | None:
    statement = select(MeterReading).where(
        MeterReading.room_id == room_id,
        MeterReading.period_start == period_start,
        MeterReading.period_end == period_end,
    )
    return db.scalar(statement)


def _invoice_exists(
    db: Session,
    room_id: int,
    period_start: date,
    period_end: date,
) -> bool:
    statement = select(Invoice.id).where(
        Invoice.room_id == room_id,
        Invoice.period_start == period_start,
        Invoice.period_end == period_end,
    )
    return db.scalar(statement) is not None


def _build_invoice_number(room_id: int, period_start: date) -> str:
    return f"INV-{room_id}-{period_start:%Y%m}"


def _build_invoice_items(
    contract: Contract,
    electricity_usage: Decimal,
    water_usage: Decimal,
) -> list[InvoiceItem]:
    rent_total = _money(contract.monthly_rent)
    electricity_total = _money(electricity_usage * contract.electricity_unit_price)
    water_total = _money(water_usage * contract.water_unit_price)

    return [
        InvoiceItem(
            item_type=InvoiceItemType.ROOM_RENT,
            description="Room rent",
            quantity=ONE_MONTH,
            unit="month",
            unit_price=_money(contract.monthly_rent),
            line_total=rent_total,
            sort_order=1,
        ),
        InvoiceItem(
            item_type=InvoiceItemType.ELECTRICITY,
            description="Electricity",
            quantity=electricity_usage,
            unit="kWh",
            unit_price=_money(contract.electricity_unit_price),
            line_total=electricity_total,
            sort_order=2,
        ),
        InvoiceItem(
            item_type=InvoiceItemType.WATER,
            description="Water",
            quantity=water_usage,
            unit="m3",
            unit_price=_money(contract.water_unit_price),
            line_total=water_total,
            sort_order=3,
        ),
    ]


def generate_invoice(
    db: Session,
    owner: User,
    payload: InvoiceGenerateRequest,
) -> Invoice:
    period_start, period_end = _month_range(payload.month)
    room = _get_owned_room(db, owner, payload.room_id)
    if room is None:
        raise InvoiceRoomNotFoundError

    if _invoice_exists(db, room.id, period_start, period_end):
        raise InvoiceDuplicateMonthError

    contract = _get_contract_for_period(db, room.id, period_start, period_end)
    if contract is None:
        raise InvoiceBillableContractNotFoundError

    meter_reading = _get_meter_reading(db, room.id, period_start, period_end)
    if meter_reading is None:
        raise InvoiceMeterReadingNotFoundError

    if any(
        value is None
        for value in (
            meter_reading.electricity_previous_value,
            meter_reading.electricity_current_value,
            meter_reading.water_previous_value,
            meter_reading.water_current_value,
        )
    ):
        raise InvoiceMeterReadingInvalidError
    if (
        meter_reading.electricity_current_value < meter_reading.electricity_previous_value
        or meter_reading.water_current_value < meter_reading.water_previous_value
    ):
        raise InvoiceMeterReadingInvalidError

    electricity_usage = _money(
        meter_reading.electricity_current_value - meter_reading.electricity_previous_value
    )
    water_usage = _money(meter_reading.water_current_value - meter_reading.water_previous_value)

    invoice = Invoice(
        room_id=room.id,
        contract_id=contract.id,
        meter_reading_id=meter_reading.id,
        invoice_number=_build_invoice_number(room.id, period_start),
        period_start=period_start,
        period_end=period_end,
        due_date=payload.due_date,
        payment_status=PaymentStatus.UNPAID,
        tenant_id_snapshot=contract.tenant_id,
        room_name_snapshot=room.name,
        tenant_name_snapshot=contract.tenant_name,
        tenant_phone_snapshot=contract.tenant_phone or "",
        tenant_email_snapshot=contract.tenant_email,
        subtotal_amount=Decimal("0.00"),
        total_amount=Decimal("0.00"),
        electricity_previous_value=meter_reading.electricity_previous_value,
        electricity_current_value=meter_reading.electricity_current_value,
        electricity_usage=electricity_usage,
        water_previous_value=meter_reading.water_previous_value,
        water_current_value=meter_reading.water_current_value,
        water_usage=water_usage,
        note=payload.note,
    )
    invoice.items = _build_invoice_items(contract, electricity_usage, water_usage)
    db.add(invoice)

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        if is_duplicate_invoice_period_error(exc):
            raise InvoiceDuplicateMonthError from exc
        raise

    db.refresh(invoice)
    return invoice


def list_invoices(db: Session, owner: User) -> list[Invoice]:
    statement = (
        select(Invoice)
        .join(Invoice.room)
        .where(Room.owner_id == owner.id)
        .order_by(Invoice.period_start.desc(), Invoice.id.desc())
    )
    return list(db.scalars(statement).all())


def get_invoice_detail(db: Session, owner: User, invoice_id: int) -> Invoice | None:
    statement = (
        select(Invoice)
        .join(Invoice.room)
        .where(Invoice.id == invoice_id, Room.owner_id == owner.id)
    )
    return db.scalar(statement)


def _get_invoice_for_tenant(db: Session, tenant: User, invoice_id: int) -> Invoice | None:
    statement = select(Invoice).where(
        Invoice.id == invoice_id,
        Invoice.tenant_id_snapshot == tenant.id,
    )
    return db.scalar(statement)


def mark_invoice_paid(db: Session, tenant: User, invoice_id: int) -> Invoice | None:
    invoice = _get_invoice_for_tenant(db, tenant, invoice_id)
    if invoice is None:
        return None

    if invoice.payment_status != PaymentStatus.UNPAID:
        raise InvoicePaymentTransitionError

    invoice.payment_status = PaymentStatus.PENDING_CONFIRMATION
    invoice.payment_marked_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(invoice)
    return invoice


def confirm_invoice_payment(db: Session, owner: User, invoice_id: int) -> Invoice | None:
    invoice = get_invoice_detail(db, owner, invoice_id)
    if invoice is None:
        return None

    if invoice.payment_status != PaymentStatus.PENDING_CONFIRMATION:
        raise InvoicePaymentTransitionError

    invoice.payment_status = PaymentStatus.PAID
    invoice.paid_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(invoice)
    return invoice


def get_public_invoice(db: Session, public_token: str) -> Invoice | None:
    statement = select(Invoice).where(Invoice.public_token == public_token)
    return db.scalar(statement)
