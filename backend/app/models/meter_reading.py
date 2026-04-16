from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, ForeignKey, Numeric, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base
from app.models.mixins import TimestampMixin

if TYPE_CHECKING:
    from app.models.contract import Contract
    from app.models.invoice import Invoice
    from app.models.room import Room


class MeterReading(TimestampMixin, Base):
    __tablename__ = "meter_readings"
    __table_args__ = (
        CheckConstraint("period_end >= period_start", name="ck_meter_readings_period_range"),
        UniqueConstraint("room_id", "period_start", "period_end", name="uq_meter_readings_room_period"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    room_id: Mapped[int] = mapped_column(ForeignKey("rooms.id"), nullable=False, index=True)
    contract_id: Mapped[int | None] = mapped_column(ForeignKey("contracts.id"), nullable=True, index=True)
    period_start: Mapped[date] = mapped_column(nullable=False)
    period_end: Mapped[date] = mapped_column(nullable=False)
    electricity_previous_value: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    electricity_current_value: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    water_previous_value: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    water_current_value: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)

    room: Mapped["Room"] = relationship(back_populates="meter_readings")
    contract: Mapped["Contract | None"] = relationship(back_populates="meter_readings")
    invoices: Mapped[list["Invoice"]] = relationship(back_populates="meter_reading")

    @property
    def month(self) -> str:
        return self.period_start.strftime("%Y-%m")

    @property
    def previous_electric(self) -> Decimal | None:
        return self.electricity_previous_value

    @property
    def current_electric(self) -> Decimal | None:
        return self.electricity_current_value

    @property
    def previous_water(self) -> Decimal | None:
        return self.water_previous_value

    @property
    def current_water(self) -> Decimal | None:
        return self.water_current_value
