from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.deps import CurrentUser, DbSession
from app.models.application import Application
from app.models.status_history import StatusHistory
from app.schemas.application import (
    ApplicationCreate,
    ApplicationRead,
    ApplicationUpdate,
    StatusChange,
    ApplicationDetail,
)

router = APIRouter(prefix="/applications", tags=["applications"])


def get_owned_application(
    db: Session, application_id: int, user_id: int
) -> Application:
    
    application = db.scalar(
        select(Application)
        .where(Application.id == application_id, Application.user_id == user_id)
        .options(selectinload(Application.history))
        .execution_options(populate_existing=True)
    )
    if application is None:
        # 404, not 403: don't reveal that another user's id exists.
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Application not found")
    return application


@router.post("", response_model=ApplicationRead, status_code=status.HTTP_201_CREATED)
def create_application(
    payload: ApplicationCreate, db: DbSession, current_user: CurrentUser
):
    application = Application(
        user_id=current_user.id,
        **payload.model_dump(),
        history=[StatusHistory(from_status=None, to_status=payload.status)],
    )
    db.add(application)
    db.commit()
    db.refresh(application)
    return application


@router.get("/{application_id}", response_model=ApplicationDetail)
def get_application(application_id: int, db: DbSession, current_user: CurrentUser):
    return get_owned_application(db, application_id, current_user.id)


@router.patch("/{application_id}", response_model=ApplicationRead)
def update_application(
    application_id: int,
    payload: ApplicationUpdate,
    db: DbSession,
    current_user: CurrentUser,
):
    application = get_owned_application(db, application_id, current_user.id)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(application, field, value)
    # The schema can only compare values sent together; compare the merged result too.
    low, high = application.salary_min, application.salary_max
    if low is not None and high is not None and low > high:
        raise HTTPException(422, "salary_min must not exceed salary_max")
    db.commit()
    db.refresh(application)
    return application


@router.delete("/{application_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_application(
    application_id: int, db: DbSession, current_user: CurrentUser
) -> None:
    application = get_owned_application(db, application_id, current_user.id)
    db.delete(application)
    db.commit()


@router.patch("/{application_id}/status", response_model=ApplicationDetail)
def change_status(
    application_id: int,
    payload: StatusChange,
    db: DbSession,
    current_user: CurrentUser,
):
    application = get_owned_application(db, application_id, current_user.id)
    if payload.status != application.status:
        application.history.append(
            StatusHistory(from_status=application.status, to_status=payload.status)
        )
        application.status = payload.status
        db.commit()
        application = get_owned_application(db, application_id, current_user.id)
    return application