from fastapi import APIRouter, HTTPException, status

from app.deps import CurrentUser, DbSession
from app.schemas.note import NoteCreate, NoteRead
from app.services import note_service

router = APIRouter(prefix="/applications/{application_id}/notes", tags=["notes"])


@router.post("", response_model=NoteRead, status_code=status.HTTP_201_CREATED)
def add_note(
    application_id: int, payload: NoteCreate, db: DbSession, current_user: CurrentUser
):
    note = note_service.add_note(db, application_id, current_user.id, payload)
    if note is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Application not found")
    return note


@router.get("", response_model=list[NoteRead])
def list_notes(application_id: int, db: DbSession, current_user: CurrentUser):
    notes = note_service.list_notes(db, application_id, current_user.id)
    if notes is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Application not found")
    return notes


@router.delete("/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_note(
    application_id: int, note_id: int, db: DbSession, current_user: CurrentUser
) -> None:
    if not note_service.delete_note(db, application_id, note_id, current_user.id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Note not found")
