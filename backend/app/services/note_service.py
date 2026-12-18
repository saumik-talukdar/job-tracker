from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.application import Application
from app.models.note import Note
from app.schemas.note import NoteCreate


def _owns_application(db: Session, application_id: int, user_id: int) -> bool:
    found = db.scalar(
        select(Application.id).where(
            Application.id == application_id, Application.user_id == user_id
        )
    )
    return found is not None


def add_note(
    db: Session, application_id: int, user_id: int, data: NoteCreate
) -> Note | None:
    if not _owns_application(db, application_id, user_id):
        return None
    note = Note(application_id=application_id, body=data.body)
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


def list_notes(db: Session, application_id: int, user_id: int) -> list[Note] | None:
    if not _owns_application(db, application_id, user_id):
        return None
    return list(
        db.scalars(
            select(Note)
            .where(Note.application_id == application_id)
            .order_by(Note.id.desc())
        )
    )


def delete_note(db: Session, application_id: int, note_id: int, user_id: int) -> bool:
    note = db.scalar(
        select(Note)
        .join(Note.application)
        .where(
            Note.id == note_id,
            Note.application_id == application_id,
            Application.user_id == user_id,
        )
    )
    if note is None:
        return False
    db.delete(note)
    db.commit()
    return True
