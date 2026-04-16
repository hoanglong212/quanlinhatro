from fastapi import APIRouter, HTTPException, Response, status

from app.api.deps import CurrentOwner, DBSession
from app.schemas.room import RoomCreate, RoomRead, RoomUpdate
from app.services.room import (
    RoomDeleteConflictError,
    RoomNameAlreadyExistsError,
    create_room,
    delete_room,
    get_room_detail,
    list_rooms,
    update_room,
)

router = APIRouter()


@router.post("", response_model=RoomRead, status_code=status.HTTP_201_CREATED)
def create_room_endpoint(
    payload: RoomCreate,
    db: DBSession,
    current_owner: CurrentOwner,
) -> RoomRead:
    try:
        room = create_room(db, current_owner, payload)
    except RoomNameAlreadyExistsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Room name already exists.",
        ) from exc

    return room


@router.get("", response_model=list[RoomRead])
def list_rooms_endpoint(db: DBSession, current_owner: CurrentOwner) -> list[RoomRead]:
    return list_rooms(db, current_owner)


@router.get("/{room_id}", response_model=RoomRead)
def get_room_detail_endpoint(
    room_id: int,
    db: DBSession,
    current_owner: CurrentOwner,
) -> RoomRead:
    room = get_room_detail(db, current_owner, room_id)
    if room is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room not found.",
        )

    return room


@router.put("/{room_id}", response_model=RoomRead)
def update_room_endpoint(
    room_id: int,
    payload: RoomUpdate,
    db: DBSession,
    current_owner: CurrentOwner,
) -> RoomRead:
    room = get_room_detail(db, current_owner, room_id)
    if room is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room not found.",
        )

    try:
        return update_room(db, room, payload)
    except RoomNameAlreadyExistsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Room name already exists.",
        ) from exc


@router.delete("/{room_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_room_endpoint(
    room_id: int,
    db: DBSession,
    current_owner: CurrentOwner,
) -> Response:
    room = get_room_detail(db, current_owner, room_id)
    if room is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room not found.",
        )

    try:
        delete_room(db, room)
    except RoomDeleteConflictError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Room cannot be deleted because it has related records.",
        ) from exc

    return Response(status_code=status.HTTP_204_NO_CONTENT)
