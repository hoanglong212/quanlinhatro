from fastapi import APIRouter, HTTPException, Response, status

from app.api.deps import CurrentOwner, DBSession
from app.schemas.maintenance_note import (
    MaintenanceNoteCreate,
    MaintenanceNoteRead,
    MaintenanceNoteUpdate,
)
from app.services.maintenance_note import (
    MaintenanceNoteRoomNotFoundError,
    create_maintenance_note,
    delete_maintenance_note,
    get_maintenance_note_detail,
    list_maintenance_notes,
    update_maintenance_note,
)

router = APIRouter()


@router.post("", response_model=MaintenanceNoteRead, status_code=status.HTTP_201_CREATED)
def create_maintenance_note_endpoint(
    payload: MaintenanceNoteCreate,
    db: DBSession,
    current_owner: CurrentOwner,
) -> MaintenanceNoteRead:
    try:
        return create_maintenance_note(db, current_owner, payload)
    except MaintenanceNoteRoomNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room not found.",
        ) from exc


@router.get("", response_model=list[MaintenanceNoteRead])
def list_maintenance_notes_endpoint(
    db: DBSession,
    current_owner: CurrentOwner,
) -> list[MaintenanceNoteRead]:
    return list_maintenance_notes(db, current_owner)


@router.get("/{note_id}", response_model=MaintenanceNoteRead)
def get_maintenance_note_detail_endpoint(
    note_id: int,
    db: DBSession,
    current_owner: CurrentOwner,
) -> MaintenanceNoteRead:
    note = get_maintenance_note_detail(db, current_owner, note_id)
    if note is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Maintenance note not found.",
        )

    return note


@router.put("/{note_id}", response_model=MaintenanceNoteRead)
def update_maintenance_note_endpoint(
    note_id: int,
    payload: MaintenanceNoteUpdate,
    db: DBSession,
    current_owner: CurrentOwner,
) -> MaintenanceNoteRead:
    note = get_maintenance_note_detail(db, current_owner, note_id)
    if note is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Maintenance note not found.",
        )

    try:
        return update_maintenance_note(db, current_owner, note, payload)
    except MaintenanceNoteRoomNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room not found.",
        ) from exc


@router.delete("/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_maintenance_note_endpoint(
    note_id: int,
    db: DBSession,
    current_owner: CurrentOwner,
) -> Response:
    note = get_maintenance_note_detail(db, current_owner, note_id)
    if note is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Maintenance note not found.",
        )

    delete_maintenance_note(db, note)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
