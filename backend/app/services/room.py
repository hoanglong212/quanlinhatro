from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.room import Room
from app.models.user import User
from app.schemas.room import RoomCreate, RoomUpdate
from app.services.db_errors import is_duplicate_room_name_error, is_room_delete_conflict_error


class RoomNameAlreadyExistsError(Exception):
    pass


class RoomDeleteConflictError(Exception):
    pass


def create_room(db: Session, owner: User, payload: RoomCreate) -> Room:
    room = Room(owner_id=owner.id, **payload.model_dump())
    db.add(room)

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        if is_duplicate_room_name_error(exc):
            raise RoomNameAlreadyExistsError from exc
        raise

    db.refresh(room)
    return room


def list_rooms(db: Session, owner: User) -> list[Room]:
    statement = (
        select(Room)
        .where(Room.owner_id == owner.id)
        .order_by(Room.created_at.desc(), Room.id.desc())
    )
    return list(db.scalars(statement).all())


def get_room_detail(db: Session, owner: User, room_id: int) -> Room | None:
    statement = select(Room).where(Room.id == room_id, Room.owner_id == owner.id)
    return db.scalar(statement)


def update_room(db: Session, room: Room, payload: RoomUpdate) -> Room:
    updates = payload.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(room, field, value)

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        if is_duplicate_room_name_error(exc):
            raise RoomNameAlreadyExistsError from exc
        raise

    db.refresh(room)
    return room


def delete_room(db: Session, room: Room) -> None:
    db.delete(room)

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        if is_room_delete_conflict_error(exc):
            raise RoomDeleteConflictError from exc
        raise
