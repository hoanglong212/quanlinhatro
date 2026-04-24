from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.maintenance_note import MaintenanceNote
from app.models.room import Room
from app.models.user import User
from app.schemas.maintenance_note import MaintenanceNoteCreate, MaintenanceNoteUpdate


class MaintenanceNoteRoomNotFoundError(Exception):
    pass


def _get_owned_room(db: Session, owner: User, room_id: int) -> Room | None:
    statement = select(Room).where(Room.id == room_id, Room.owner_id == owner.id)
    return db.scalar(statement)


def list_maintenance_notes(db: Session, owner: User) -> list[MaintenanceNote]:
    statement = (
        select(MaintenanceNote)
        .join(MaintenanceNote.room)
        .where(Room.owner_id == owner.id)
        .order_by(MaintenanceNote.note_date.desc(), MaintenanceNote.id.desc())
    )
    return list(db.scalars(statement).all())


def get_maintenance_note_detail(
    db: Session,
    owner: User,
    note_id: int,
) -> MaintenanceNote | None:
    statement = (
        select(MaintenanceNote)
        .join(MaintenanceNote.room)
        .where(MaintenanceNote.id == note_id, Room.owner_id == owner.id)
    )
    return db.scalar(statement)


def create_maintenance_note(
    db: Session,
    owner: User,
    payload: MaintenanceNoteCreate,
) -> MaintenanceNote:
    room = _get_owned_room(db, owner, payload.room_id)
    if room is None:
        raise MaintenanceNoteRoomNotFoundError

    note = MaintenanceNote(**payload.model_dump())
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


def update_maintenance_note(
    db: Session,
    owner: User,
    note: MaintenanceNote,
    payload: MaintenanceNoteUpdate,
) -> MaintenanceNote:
    updates = payload.model_dump(exclude_unset=True)
    if "room_id" in updates:
        room = _get_owned_room(db, owner, updates["room_id"])
        if room is None:
            raise MaintenanceNoteRoomNotFoundError

    for field, value in updates.items():
        setattr(note, field, value)

    db.commit()
    db.refresh(note)
    return note


def delete_maintenance_note(db: Session, note: MaintenanceNote) -> None:
    db.delete(note)
    db.commit()
