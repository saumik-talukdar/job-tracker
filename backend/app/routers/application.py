from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.deps import CurrentUser, DbSession
from app.models.application import Application
from app.schemas.application import (
    ApplicationCreate,
    ApplicationDetail,
    ApplicationList,
    ApplicationQuery,
    ApplicationRead,
    ApplicationUpdate,
    StatusChange,
)
from app.services import application_service

router = APIRouter(prefix="/applications", tags=["applications"])


def _get_or_404(db: Session, application_id: int, user_id: int) -> Application:
    application = application_service.get_owned(db, application_id, user_id)
    if application is None:
        # 404, not 403: don't reveal that another user's id exists.
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Application not found")
    return application


@router.post("", response_model=ApplicationRead, status_code=status.HTTP_201_CREATED)
def create_application(
    payload: ApplicationCreate, db: DbSession, current_user: CurrentUser
):
    return application_service.create(db, current_user.id, payload)


@router.get("/{application_id}", response_model=ApplicationDetail)
def get_application(application_id: int, db: DbSession, current_user: CurrentUser):
    return _get_or_404(db, application_id, current_user.id)


@router.patch("/{application_id}", response_model=ApplicationRead)
def update_application(
    application_id: int,
    payload: ApplicationUpdate,
    db: DbSession,
    current_user: CurrentUser,
):
    application = _get_or_404(db, application_id, current_user.id)
    try:
        return application_service.update(
            db, application, payload.model_dump(exclude_unset=True)
        )
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


@router.delete("/{application_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_application(
    application_id: int, db: DbSession, current_user: CurrentUser
) -> None:
    application = _get_or_404(db, application_id, current_user.id)
    application_service.delete(db, application)


@router.patch("/{application_id}/status", response_model=ApplicationDetail)
def change_status(
    application_id: int,
    payload: StatusChange,
    db: DbSession,
    current_user: CurrentUser,
):
    application = _get_or_404(db, application_id, current_user.id)
    return application_service.change_status(db, application, payload.status)


@router.get("", response_model=ApplicationList)
def list_applications(
    params: Annotated[ApplicationQuery, Query()],
    db: DbSession,
    current_user: CurrentUser,
):
    items, total = application_service.list_for_user(db, current_user.id, params)
    return ApplicationList(
        items=[ApplicationRead.model_validate(item) for item in items],
        total=total,
        page=params.page,
        page_size=params.page_size,
    )
