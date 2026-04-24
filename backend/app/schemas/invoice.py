from datetime import date, datetime, timezone
from typing import Annotated

from pydantic import Field

from app.models.enums import PaymentStatus
from app.schemas.invoice_item import InvoiceItemBase, InvoiceItemRead
from app.schemas.common import MeterValue, MoneyAmount, SchemaModel, TimestampedReadModel

InvoiceMonth = Annotated[
    str,
    Field(pattern=r"^\d{4}-(0[1-9]|1[0-2])$"),
]


class InvoiceGenerateRequest(SchemaModel):
    # Billing is based on the contract valid for the requested month.
    room_id: int
    month: InvoiceMonth
    due_date: date | None = None
    note: str | None = None


class InvoiceBase(SchemaModel):
    room_id: int
    contract_id: int
    meter_reading_id: int | None = None
    invoice_number: str = Field(min_length=1, max_length=50)
    public_token: str | None = Field(default=None, max_length=128)
    period_start: date
    period_end: date
    issued_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    due_date: date | None = None
    payment_status: PaymentStatus = PaymentStatus.UNPAID
    payment_marked_at: datetime | None = None
    paid_at: datetime | None = None
    room_name_snapshot: str = Field(min_length=1, max_length=100)
    tenant_name_snapshot: str = Field(min_length=1, max_length=255)
    tenant_phone_snapshot: str = Field(min_length=1, max_length=32)
    tenant_email_snapshot: str | None = Field(default=None, max_length=255)
    electricity_previous_value: MeterValue | None = None
    electricity_current_value: MeterValue | None = None
    electricity_usage: MeterValue | None = None
    water_previous_value: MeterValue | None = None
    water_current_value: MeterValue | None = None
    water_usage: MeterValue | None = None
    note: str | None = None


class InvoiceCreate(InvoiceBase):
    items: list[InvoiceItemBase] = Field(min_length=1)


class InvoiceUpdate(SchemaModel):
    due_date: date | None = None
    payment_status: PaymentStatus | None = None
    payment_marked_at: datetime | None = None
    paid_at: datetime | None = None
    note: str | None = None


class InvoiceRead(TimestampedReadModel):
    room_id: int
    contract_id: int
    meter_reading_id: int | None
    invoice_number: str
    public_token: str
    period_start: date
    period_end: date
    issued_at: datetime
    due_date: date | None
    payment_status: PaymentStatus
    payment_marked_at: datetime | None
    paid_at: datetime | None
    room_name_snapshot: str
    tenant_name_snapshot: str
    tenant_phone_snapshot: str
    tenant_email_snapshot: str | None
    subtotal_amount: MoneyAmount
    total_amount: MoneyAmount
    electricity_previous_value: MeterValue | None
    electricity_current_value: MeterValue | None
    electricity_usage: MeterValue | None
    water_previous_value: MeterValue | None
    water_current_value: MeterValue | None
    water_usage: MeterValue | None
    note: str | None
    items: list[InvoiceItemRead]


class InvoicePublicRead(InvoiceRead):
    pass


class VnpayPaymentRead(SchemaModel):
    payment_url: str
    qr_payload: str
    amount: MoneyAmount
    invoice_number: str
    expires_at: datetime


class VnpayReturnRead(SchemaModel):
    success: bool
    invoice_id: int | None
    payment_status: PaymentStatus | None
    response_code: str
    transaction_status: str
    message: str
