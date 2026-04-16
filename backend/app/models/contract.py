from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, Computed, ForeignKey, Numeric, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base
from app.models.enums import ContractStatus, build_enum
from app.models.mixins import TimestampMixin

if TYPE_CHECKING:
    from app.models.invoice import Invoice
    from app.models.meter_reading import MeterReading
    from app.models.room import Room
    from app.models.user import User


class Contract(TimestampMixin, Base):
    __tablename__ = "contracts"
    __table_args__ = (
        CheckConstraint("end_date IS NULL OR end_date >= start_date", name="ck_contracts_date_range"),
        UniqueConstraint("active_room_id", name="uq_contracts_active_room_id"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    room_id: Mapped[int] = mapped_column(ForeignKey("rooms.id"), nullable=False, index=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    active_room_id: Mapped[int | None] = mapped_column(
        Computed("CASE WHEN status = 'active' THEN room_id ELSE NULL END", persisted=True),
        nullable=True,
    )
    tenant_name: Mapped[str] = mapped_column(String(255), nullable=False)
    tenant_phone: Mapped[str | None] = mapped_column(String(32), nullable=True)
    tenant_email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    start_date: Mapped[date] = mapped_column(nullable=False)
    end_date: Mapped[date | None] = mapped_column(nullable=True)
    status: Mapped[ContractStatus] = mapped_column(
        build_enum(ContractStatus, length=32),
        default=ContractStatus.ACTIVE,
        nullable=False,
    )
    monthly_rent: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    deposit_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"), nullable=False)
    electricity_unit_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    water_unit_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)

    room: Mapped["Room"] = relationship(back_populates="contracts")
    tenant: Mapped["User"] = relationship(back_populates="tenant_contracts")
    meter_readings: Mapped[list["MeterReading"]] = relationship(back_populates="contract")
    invoices: Mapped[list["Invoice"]] = relationship(back_populates="contract")
