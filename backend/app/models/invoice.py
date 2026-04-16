
import secrets
from datetime import datetime, date
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Numeric, String, Text, UniqueConstraint, event, func, inspect
from sqlalchemy.orm import Mapped, Session, mapped_column, relationship

from app.db.base_class import Base
from app.models.enums import PaymentStatus, build_enum
from app.models.mixins import TimestampMixin

if TYPE_CHECKING:
    from app.models.contract import Contract
    from app.models.invoice_item import InvoiceItem
    from app.models.message import Message
    from app.models.meter_reading import MeterReading
    from app.models.room import Room


def generate_public_token() -> str:
    return secrets.token_urlsafe(32)


MONEY_QUANTUM = Decimal("0.01")


class Invoice(TimestampMixin, Base):
    __tablename__ = "invoices"
    __table_args__ = (
        CheckConstraint("period_end >= period_start", name="ck_invoices_period_range"),
        UniqueConstraint("room_id", "period_start", "period_end", name="uq_invoices_room_period"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    room_id: Mapped[int] = mapped_column(ForeignKey("rooms.id"), nullable=False, index=True)
    contract_id: Mapped[int] = mapped_column(ForeignKey("contracts.id"), nullable=False, index=True)
    meter_reading_id: Mapped[int | None] = mapped_column(
        ForeignKey("meter_readings.id"),
        nullable=True,
        index=True,
    )
    invoice_number: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    public_token: Mapped[str] = mapped_column(
        String(128),
        unique=True,
        index=True,
        default=generate_public_token,
        nullable=False,
    )
    period_start: Mapped[date] = mapped_column(nullable=False)
    period_end: Mapped[date] = mapped_column(nullable=False)
    issued_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    due_date: Mapped[date | None] = mapped_column(nullable=True)
    payment_status: Mapped[PaymentStatus] = mapped_column(
        build_enum(PaymentStatus, length=32),
        default=PaymentStatus.UNPAID,
        nullable=False,
    )
    payment_marked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    paid_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    # Immutable tenant identity used for payment authorization.
    tenant_id_snapshot: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    room_name_snapshot: Mapped[str] = mapped_column(String(100), nullable=False)
    tenant_name_snapshot: Mapped[str] = mapped_column(String(255), nullable=False)
    tenant_phone_snapshot: Mapped[str] = mapped_column(String(32), nullable=False)
    tenant_email_snapshot: Mapped[str | None] = mapped_column(String(255), nullable=True)
    subtotal_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    total_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    electricity_previous_value: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    electricity_current_value: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    electricity_usage: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    water_previous_value: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    water_current_value: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    water_usage: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)

    room: Mapped["Room"] = relationship(back_populates="invoices")
    contract: Mapped["Contract"] = relationship(back_populates="invoices")
    meter_reading: Mapped["MeterReading | None"] = relationship(back_populates="invoices")
    items: Mapped[list["InvoiceItem"]] = relationship(
        back_populates="invoice",
        cascade="all, delete-orphan",
        order_by="InvoiceItem.sort_order",
    )
    messages: Mapped[list["Message"]] = relationship(
        back_populates="invoice",
        cascade="all, delete-orphan",
    )

    def derive_amounts_from_items(self) -> tuple[Decimal, Decimal]:
        subtotal = sum(
            (item.line_total for item in self.items if not inspect(item).deleted),
            Decimal("0.00"),
        ).quantize(MONEY_QUANTUM)
        total = subtotal
        return subtotal, total

    def sync_amounts_from_items(self) -> None:
        self.subtotal_amount, self.total_amount = self.derive_amounts_from_items()


@event.listens_for(Session, "before_flush")
def sync_invoice_totals_from_items(
    session: Session,
    flush_context: object,
    instances: object,
) -> None:
    from app.models.invoice_item import InvoiceItem

    invoices_to_sync: set[Invoice] = set()

    for obj in session.new.union(session.dirty).union(session.deleted):
        if isinstance(obj, Invoice):
            if obj not in session.deleted:
                invoices_to_sync.add(obj)
            continue

        if not isinstance(obj, InvoiceItem):
            continue

        if obj.invoice is not None and obj.invoice not in session.deleted:
            invoices_to_sync.add(obj.invoice)
            continue

        if obj.invoice_id is None:
            continue

        invoice = session.get(Invoice, obj.invoice_id)
        if invoice is not None and invoice not in session.deleted:
            invoices_to_sync.add(invoice)

    for invoice in invoices_to_sync:
        invoice.sync_amounts_from_items()
