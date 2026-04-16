from typing import NoReturn

from fastapi import APIRouter, HTTPException, Response, status

from app.api.deps import CurrentOwner, DBSession
from app.schemas.meter_reading import (
    MeterReadingCreate,
    MeterReadingRead,
    MeterReadingUpdate,
)
from app.services.meter_reading import (
    MeterReadingDeleteConflictError,
    MeterReadingDuplicateMonthError,
    MeterReadingInvalidValueError,
    MeterReadingRoomNotFoundError,
    create_meter_reading,
    delete_meter_reading,
    get_meter_reading_detail,
    list_meter_readings,
    list_meter_readings_for_room,
    update_meter_reading,
)

router = APIRouter()
HTTP_422_UNPROCESSABLE = 422


def _raise_meter_reading_error(exc: Exception) -> NoReturn:
    if isinstance(exc, MeterReadingRoomNotFoundError):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room not found.",
        ) from exc

    if isinstance(exc, MeterReadingDuplicateMonthError):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Meter reading already exists for this room and month.",
        ) from exc

    if isinstance(exc, MeterReadingInvalidValueError):
        raise HTTPException(
            status_code=HTTP_422_UNPROCESSABLE,
            detail="Current readings must be greater than or equal to previous readings.",
        ) from exc

    if isinstance(exc, MeterReadingDeleteConflictError):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Meter reading cannot be deleted because it is referenced by an invoice.",
        ) from exc

    raise exc


@router.post("", response_model=MeterReadingRead, status_code=status.HTTP_201_CREATED)
def create_meter_reading_endpoint(
    payload: MeterReadingCreate,
    db: DBSession,
    current_owner: CurrentOwner,
) -> MeterReadingRead:
    try:
        return create_meter_reading(db, current_owner, payload)
    except (
        MeterReadingRoomNotFoundError,
        MeterReadingDuplicateMonthError,
        MeterReadingInvalidValueError,
    ) as exc:
        _raise_meter_reading_error(exc)


@router.get("", response_model=list[MeterReadingRead])
def list_meter_readings_endpoint(
    db: DBSession,
    current_owner: CurrentOwner,
) -> list[MeterReadingRead]:
    return list_meter_readings(db, current_owner)


@router.get("/room/{room_id}", response_model=list[MeterReadingRead])
def list_meter_readings_for_room_endpoint(
    room_id: int,
    db: DBSession,
    current_owner: CurrentOwner,
) -> list[MeterReadingRead]:
    readings = list_meter_readings_for_room(db, current_owner, room_id)
    if readings is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room not found.",
        )

    return readings


@router.get("/{reading_id}", response_model=MeterReadingRead)
def get_meter_reading_detail_endpoint(
    reading_id: int,
    db: DBSession,
    current_owner: CurrentOwner,
) -> MeterReadingRead:
    reading = get_meter_reading_detail(db, current_owner, reading_id)
    if reading is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Meter reading not found.",
        )

    return reading


@router.put("/{reading_id}", response_model=MeterReadingRead)
def update_meter_reading_endpoint(
    reading_id: int,
    payload: MeterReadingUpdate,
    db: DBSession,
    current_owner: CurrentOwner,
) -> MeterReadingRead:
    reading = get_meter_reading_detail(db, current_owner, reading_id)
    if reading is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Meter reading not found.",
        )

    try:
        return update_meter_reading(db, reading, payload)
    except (MeterReadingDuplicateMonthError, MeterReadingInvalidValueError) as exc:
        _raise_meter_reading_error(exc)


@router.delete("/{reading_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_meter_reading_endpoint(
    reading_id: int,
    db: DBSession,
    current_owner: CurrentOwner,
) -> Response:
    reading = get_meter_reading_detail(db, current_owner, reading_id)
    if reading is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Meter reading not found.",
        )

    try:
        delete_meter_reading(db, reading)
    except MeterReadingDeleteConflictError as exc:
        _raise_meter_reading_error(exc)

    return Response(status_code=status.HTTP_204_NO_CONTENT)
