from datetime import date, datetime, timedelta, timezone

from sqlalchemy import extract, func, select
from sqlalchemy.orm import Session

from app.models.application import Application
from app.models.enums import ApplicationStatus
from app.schemas.stats import MonthlyCount, StatusSummary

# "Response" = the employer did something: interviewed, offered or rejected.
RESPONDED = (
    ApplicationStatus.INTERVIEW,
    ApplicationStatus.OFFER,
    ApplicationStatus.REJECTED,
)


def summary(db: Session, user_id: int) -> StatusSummary:
    rows = db.execute(
        select(Application.status, func.count())
        .where(Application.user_id == user_id)
        .group_by(Application.status)
    ).all()
    by_status = {status: 0 for status in ApplicationStatus}
    for status, count in rows:
        by_status[status] = count
    total = sum(by_status.values())
    responded = sum(by_status[status] for status in RESPONDED)
    rate = round(responded / total * 100, 1) if total else 0.0
    return StatusSummary(total=total, by_status=by_status, response_rate=rate)


def _last_12_months(today: date) -> list[tuple[int, int]]:
    months: list[tuple[int, int]] = []
    year, month = today.year, today.month
    for _ in range(12):
        months.append((year, month))
        month -= 1
        if month == 0:
            year, month = year - 1, 12
    return months[::-1]  # oldest first


def monthly(db: Session, user_id: int) -> list[MonthlyCount]:
    months = _last_12_months(date.today())
    start = date(months[0][0], months[0][1], 1)
    year = extract("year", Application.applied_date)
    month = extract("month", Application.applied_date)
    rows = db.execute(
        select(year, month, func.count())
        .where(Application.user_id == user_id, Application.applied_date >= start)
        .group_by(year, month)
    ).all()
    counts = {(int(y), int(m)): n for y, m, n in rows}
    return [
        MonthlyCount(month=f"{y}-{m:02d}", count=counts.get((y, m), 0))
        for y, m in months
    ]


def upcoming(db: Session, user_id: int, days: int = 14) -> list[Application]:
    now = datetime.now(timezone.utc)
    return list(
        db.scalars(
            select(Application)
            .where(
                Application.user_id == user_id,
                Application.interview_date.is_not(None),
                Application.interview_date >= now,
                Application.interview_date <= now + timedelta(days=days),
                Application.status.not_in(
                    [ApplicationStatus.REJECTED, ApplicationStatus.WITHDRAWN]
                ),
            )
            .order_by(Application.interview_date)
        )
    )