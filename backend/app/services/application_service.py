from sqlalchemy import Select, select, func, ColumnElement, or_
from sqlalchemy.orm import Session, selectinload

from app.models.application import Application
from app.models.enums import ApplicationStatus
from app.models.status_history import StatusHistory
from app.schemas.application import ApplicationCreate, ApplicationQuery


def _owned_query(application_id: int, user_id: int) -> Select[tuple[Application]]:
    return (
        select(Application)
        .where(Application.id == application_id, Application.user_id == user_id)
        .options(selectinload(Application.history),selectinload(Application.notes))
        .execution_options(populate_existing=True)
    )


def get_owned(db: Session, application_id: int, user_id: int) -> Application | None:
    return db.scalar(_owned_query(application_id, user_id))


def create(db: Session, user_id: int, data: ApplicationCreate) -> Application:
    application = Application(
        user_id=user_id,
        **data.model_dump(),
        history=[StatusHistory(from_status=None, to_status=data.status)],
    )
    db.add(application)
    db.commit()
    db.refresh(application)
    return application


def update(db: Session, application: Application, changes: dict) -> Application:
    for field, value in changes.items():
        setattr(application, field, value)
    low, high = application.salary_min, application.salary_max
    if low is not None and high is not None and low > high:
        db.rollback()
        raise ValueError("salary_min must not exceed salary_max")
    db.commit()
    db.refresh(application)
    return application


def delete(db: Session, application: Application) -> None:
    db.delete(application)
    db.commit()


def change_status(
    db: Session, application: Application, new_status: ApplicationStatus
) -> Application:
    if new_status == application.status:
        return application
    application.history.append(
        StatusHistory(from_status=application.status, to_status=new_status)
    )
    application.status = new_status
    db.commit()
    return db.execute(
        _owned_query(application.id, application.user_id)
    ).scalar_one()


SORT_ORDERS = {
    "applied_date": [Application.applied_date.asc(), Application.id.asc()],
    "-applied_date": [Application.applied_date.desc(), Application.id.desc()],
    "company": [func.lower(Application.company).asc(), Application.id.asc()],
    "-company": [func.lower(Application.company).desc(), Application.id.desc()],
}


def _escape_like(value: str) -> str:
    # Without this, searching for "%" or "_" would act as a wildcard.
    return value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def _conditions(user_id: int, params: ApplicationQuery) -> list[ColumnElement[bool]]:
    conditions = [Application.user_id == user_id]
    if params.status is not None:
        conditions.append(Application.status == params.status)
    if params.source:
        conditions.append(func.lower(Application.source) == params.source.lower())
    if params.from_date is not None:
        conditions.append(Application.applied_date >= params.from_date)
    if params.to_date is not None:
        conditions.append(Application.applied_date <= params.to_date)
    if params.q:
        pattern = f"%{_escape_like(params.q)}%"
        conditions.append(
            or_(
                Application.company.ilike(pattern, escape="\\"),
                Application.role_title.ilike(pattern, escape="\\"),
            )
        )
    return conditions


def list_for_user(
    db: Session, user_id: int, params: ApplicationQuery
) -> tuple[list[Application], int]:
    conditions = _conditions(user_id, params)
    total = db.scalar(
        select(func.count()).select_from(Application).where(*conditions)
    ) or 0
    items = db.scalars(
        select(Application)
        .where(*conditions)
        .order_by(*SORT_ORDERS[params.sort])
        .offset((params.page - 1) * params.page_size)
        .limit(params.page_size)
    ).all()
    return list(items), total
