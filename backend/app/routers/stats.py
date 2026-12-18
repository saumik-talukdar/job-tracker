from fastapi import APIRouter

from app.deps import CurrentUser, DbSession
from app.schemas.stats import MonthlyCount, StatusSummary, UpcomingInterview
from app.services import stats_service

router = APIRouter(prefix="/stats", tags=["stats"])


@router.get("/summary", response_model=StatusSummary)
def summary(db: DbSession, current_user: CurrentUser):
    return stats_service.summary(db, current_user.id)


@router.get("/monthly", response_model=list[MonthlyCount])
def monthly(db: DbSession, current_user: CurrentUser):
    return stats_service.monthly(db, current_user.id)


@router.get("/upcoming", response_model=list[UpcomingInterview])
def upcoming(db: DbSession, current_user: CurrentUser):
    return stats_service.upcoming(db, current_user.id)
