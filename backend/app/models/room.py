from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, ForeignKey, Numeric, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base
from app.models.mixins import TimestampMixin

if TYPE_CHECKING:
    from app.models.contract import Contract
    from app.models.invoice import Invoice
    from app.models.maintenance_note import MaintenanceNote
    from app.models.meter_reading import MeterReading
    from app.models.user import User


class Room(TimestampMixin, Base):
    __tablename__ = "rooms"
    __table_args__ = (
        UniqueConstraint("owner_id", "name", name="uq_rooms_owner_name"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    area_sqm: Mapped[Decimal | None] = mapped_column(Numeric(8, 2), nullable=True)
    default_monthly_rent: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    default_electricity_unit_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    default_water_unit_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    owner: Mapped["User"] = relationship(back_populates="rooms")
    contracts: Mapped[list["Contract"]] = relationship(back_populates="room")
    meter_readings: Mapped[list["MeterReading"]] = relationship(back_populates="room")
    invoices: Mapped[list["Invoice"]] = relationship(back_populates="room")
    maintenance_notes: Mapped[list["MaintenanceNote"]] = relationship(back_populates="room")
