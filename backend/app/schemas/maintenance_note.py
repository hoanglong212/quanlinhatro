from datetime import date
from decimal import Decimal

from pydantic import Field

from app.schemas.common import MoneyAmount, SchemaModel, TimestampedReadModel


class MaintenanceNoteBase(SchemaModel):
    room_id: int
    note_date: date
    title: str = Field(min_length=1, max_length=255)
    amount: MoneyAmount = Decimal("0")
    items: str | None = None
    note: str | None = None


class MaintenanceNoteCreate(MaintenanceNoteBase):
    pass


class MaintenanceNoteUpdate(SchemaModel):
    room_id: int | None = None
    note_date: date | None = None
    title: str | None = Field(default=None, min_length=1, max_length=255)
    amount: MoneyAmount | None = None
    items: str | None = None
    note: str | None = None


class MaintenanceNoteRead(TimestampedReadModel):
    room_id: int
    room_name: str
    note_date: date
    title: str
    amount: MoneyAmount
    items: str | None
    note: str | None
