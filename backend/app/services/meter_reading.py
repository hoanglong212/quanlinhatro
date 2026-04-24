import calendar
from datetime import date
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.invoice import Invoice
from app.models.meter_reading import MeterReading
from app.models.room import Room
from app.models.user import User
from app.schemas.meter_reading import MeterReadingCreate, MeterReadingUpdate
from app.services.db_errors import (
    is_duplicate_meter_reading_error,
    is_meter_reading_delete_conflict_error,
)


class MeterReadingRoomNotFoundError(Exception):
    pass


class MeterReadingDuplicateMonthError(Exception):
    pass


class MeterReadingInvalidValueError(Exception):
    pass


class MeterReadingDeleteConflictError(Exception):
    pass


NON_NULL_UPDATE_FIELDS = {
    "month",
    "previous_electric",
    "current_electric",
    "previous_water",
    "current_water",
}


def _month_range(month: str) -> tuple[date, date]:
    year, month_number = (int(part) for part in month.split("-"))
    last_day = calendar.monthrange(year, month_number)[1]
    return date(year, month_number, 1), date(year, month_number, last_day)


def _get_owned_room(db: Session, owner: User, room_id: int) -> Room | None:
    statement = select(Room).where(Room.id == room_id, Room.owner_id == owner.id)
    return db.scalar(statement)


def _get_reading_for_owner(db: Session, owner: User, reading_id: int) -> MeterReading | None:
    statement = (
        select(MeterReading)
        .join(MeterReading.room)
        .where(MeterReading.id == reading_id, Room.owner_id == owner.id)
    )
    return db.scalar(statement)


def _duplicate_month_exists(
    db: Session,
    room_id: int,
    period_start: date,
    period_end: date,
    *,
    exclude_reading_id: int | None = None,
) -> bool:
    statement = select(MeterReading.id).where(
        MeterReading.room_id == room_id,
        MeterReading.period_start == period_start,
        MeterReading.period_end == period_end,
    )
    if exclude_reading_id is not None:
        statement = statement.where(MeterReading.id != exclude_reading_id)

    return db.scalar(statement) is not None


def _validate_reading_values(
    previous_electric: Decimal | None,
    current_electric: Decimal | None,
    previous_water: Decimal | None,
    current_water: Decimal | None,
) -> None:
    if any(
        value is None
        for value in (
            previous_electric,
            current_electric,
            previous_water,
            current_water,
        )
    ):
        raise MeterReadingInvalidValueError

    if current_electric < previous_electric:
        raise MeterReadingInvalidValueError

    if current_water < previous_water:
        raise MeterReadingInvalidValueError


def _get_latest_reading_before_period(
    db: Session,
    room_id: int,
    period_start: date,
) -> MeterReading | None:
    statement = (
        select(MeterReading)
        .where(
            MeterReading.room_id == room_id,
            MeterReading.period_end < period_start,
        )
        .order_by(MeterReading.period_end.desc(), MeterReading.id.desc())
    )
    return db.scalar(statement)


def _meter_reading_has_invoices(db: Session, reading_id: int) -> bool:
    invoice_id = db.scalar(select(Invoice.id).where(Invoice.meter_reading_id == reading_id))
    return invoice_id is not None


def create_meter_reading(
    db: Session,
    owner: User,
    payload: MeterReadingCreate,
) -> MeterReading:
    room = _get_owned_room(db, owner, payload.room_id)
    if room is None:
        raise MeterReadingRoomNotFoundError

    period_start, period_end = _month_range(payload.month)
    if _duplicate_month_exists(db, room.id, period_start, period_end):
        raise MeterReadingDuplicateMonthError

    previous_electric = payload.previous_electric
    previous_water = payload.previous_water
    if previous_electric is None or previous_water is None:
        previous_reading = _get_latest_reading_before_period(db, room.id, period_start)
        if previous_reading is None:
            raise MeterReadingInvalidValueError
        if previous_electric is None:
            previous_electric = previous_reading.electricity_current_value
        if previous_water is None:
            previous_water = previous_reading.water_current_value

    _validate_reading_values(
        previous_electric,
        payload.current_electric,
        previous_water,
        payload.current_water,
    )

    reading = MeterReading(
        room_id=room.id,
        period_start=period_start,
        period_end=period_end,
        electricity_previous_value=previous_electric,
        electricity_current_value=payload.current_electric,
        water_previous_value=previous_water,
        water_current_value=payload.current_water,
        note=payload.note,
    )
    db.add(reading)

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        if is_duplicate_meter_reading_error(exc):
            raise MeterReadingDuplicateMonthError from exc
        raise

    db.refresh(reading)
    return reading


def list_meter_readings(db: Session, owner: User) -> list[MeterReading]:
    statement = (
        select(MeterReading)
        .join(MeterReading.room)
        .where(Room.owner_id == owner.id)
        .order_by(MeterReading.period_start.desc(), MeterReading.id.desc())
    )
    return list(db.scalars(statement).all())


def list_meter_readings_for_room(
    db: Session,
    owner: User,
    room_id: int,
) -> list[MeterReading] | None:
    room = _get_owned_room(db, owner, room_id)
    if room is None:
        return None

    statement = (
        select(MeterReading)
        .where(MeterReading.room_id == room.id)
        .order_by(MeterReading.period_start.desc(), MeterReading.id.desc())
    )
    return list(db.scalars(statement).all())


def get_meter_reading_detail(
    db: Session,
    owner: User,
    reading_id: int,
) -> MeterReading | None:
    return _get_reading_for_owner(db, owner, reading_id)


def update_meter_reading(
    db: Session,
    reading: MeterReading,
    payload: MeterReadingUpdate,
) -> MeterReading:
    updates = payload.model_dump(exclude_unset=True)
    for field in NON_NULL_UPDATE_FIELDS:
        if field in updates and updates[field] is None:
            raise MeterReadingInvalidValueError

    if "month" in updates:
        period_start, period_end = _month_range(updates["month"])
    else:
        period_start, period_end = reading.period_start, reading.period_end

    previous_electric = updates.get(
        "previous_electric",
        reading.electricity_previous_value,
    )
    current_electric = updates.get(
        "current_electric",
        reading.electricity_current_value,
    )
    previous_water = updates.get(
        "previous_water",
        reading.water_previous_value,
    )
    current_water = updates.get(
        "current_water",
        reading.water_current_value,
    )
    _validate_reading_values(
        previous_electric,
        current_electric,
        previous_water,
        current_water,
    )

    if _duplicate_month_exists(
        db,
        reading.room_id,
        period_start,
        period_end,
        exclude_reading_id=reading.id,
    ):
        raise MeterReadingDuplicateMonthError

    reading.period_start = period_start
    reading.period_end = period_end
    reading.electricity_previous_value = previous_electric
    reading.electricity_current_value = current_electric
    reading.water_previous_value = previous_water
    reading.water_current_value = current_water
    if "note" in updates:
        reading.note = updates["note"]

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        if is_duplicate_meter_reading_error(exc):
            raise MeterReadingDuplicateMonthError from exc
        raise

    db.refresh(reading)
    return reading


def delete_meter_reading(db: Session, reading: MeterReading) -> None:
    if _meter_reading_has_invoices(db, reading.id):
        raise MeterReadingDeleteConflictError

    db.delete(reading)

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        if is_meter_reading_delete_conflict_error(exc):
            raise MeterReadingDeleteConflictError from exc
        raise
