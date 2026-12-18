from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.enums import ApplicationStatus


class StatusSummary(BaseModel):
    total: int
    by_status: dict[ApplicationStatus, int]
    response_rate: float  # percent, 0 to 100


class MonthlyCount(BaseModel):
    month: str  # "2026-12"
    count: int


class UpcomingInterview(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    company: str
    role_title: str
    status: ApplicationStatus
    interview_date: datetime
