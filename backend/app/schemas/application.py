from datetime import date, datetime, timezone
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.models.enums import ApplicationStatus
from app.schemas.note import NoteRead


class _ApplicationRules(BaseModel):
    """Validators shared by the create and update schemas."""

    # Order matters: reject_null runs before strip_text for the same field.
    @field_validator("company", "role_title", "applied_date", check_fields=False)
    @classmethod
    def reject_null(cls, value):
        if value is None:
            raise ValueError("must not be null")
        return value

    @field_validator("company", "role_title", check_fields=False)
    @classmethod
    def strip_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("must not be blank")
        return value

    @field_validator("job_url", check_fields=False)
    @classmethod
    def check_url(cls, value: str | None) -> str | None:
        if value is not None and not value.startswith(("http://", "https://")):
            raise ValueError("must start with http:// or https://")
        return value

    @field_validator("interview_date", check_fields=False)
    @classmethod
    def make_timezone_aware(cls, value: datetime | None) -> datetime | None:
        if value is not None and value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value

    @model_validator(mode="after")
    def check_salary_range(self):
        low = getattr(self, "salary_min", None)
        high = getattr(self, "salary_max", None)
        if low is not None and high is not None and low > high:
            raise ValueError("salary_min must not exceed salary_max")
        return self


class ApplicationCreate(_ApplicationRules):
    company: str = Field(max_length=120)
    role_title: str = Field(max_length=120)
    status: ApplicationStatus = ApplicationStatus.APPLIED
    job_url: str | None = Field(default=None, max_length=500)
    location: str | None = Field(default=None, max_length=100)
    source: str | None = Field(default=None, max_length=50)
    salary_min: int | None = Field(default=None, ge=0)
    salary_max: int | None = Field(default=None, ge=0)
    applied_date: date = Field(default_factory=date.today)
    interview_date: datetime | None = None

    @field_validator("interview_date")
    @classmethod
    def interview_in_future(cls, value: datetime | None) -> datetime | None:
        if value is not None:
            aware = value if value.tzinfo else value.replace(tzinfo=timezone.utc)
            if aware <= datetime.now(timezone.utc):
                raise ValueError("interview_date must be in the future")
        return value


class ApplicationUpdate(_ApplicationRules):
    """PATCH body: every field optional. Status changes use their own endpoint."""

    model_config = ConfigDict(extra="forbid")

    company: str | None = Field(default=None, max_length=120)
    role_title: str | None = Field(default=None, max_length=120)
    job_url: str | None = Field(default=None, max_length=500)
    location: str | None = Field(default=None, max_length=100)
    source: str | None = Field(default=None, max_length=50)
    salary_min: int | None = Field(default=None, ge=0)
    salary_max: int | None = Field(default=None, ge=0)
    applied_date: date | None = None
    interview_date: datetime | None = None


class ApplicationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    company: str
    role_title: str
    status: ApplicationStatus
    job_url: str | None
    location: str | None
    source: str | None
    salary_min: int | None
    salary_max: int | None
    applied_date: date
    interview_date: datetime | None
    created_at: datetime
    updated_at: datetime

class ApplicationQuery(BaseModel):
    model_config = ConfigDict(extra="forbid")

    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)
    status: ApplicationStatus | None = None
    source: str | None = Field(default=None, max_length=50)
    from_date: date | None = None
    to_date: date | None = None
    q: str | None = Field(default=None, max_length=100)
    sort: Literal["applied_date", "-applied_date", "company", "-company"] = (
        "-applied_date"
    )

    @field_validator("q")
    @classmethod
    def strip_query(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return value.strip() or None

    @model_validator(mode="after")
    def check_date_range(self):
        if self.from_date and self.to_date and self.from_date > self.to_date:
            raise ValueError("from_date must not be after to_date")
        return self


class ApplicationList(BaseModel):
    items: list[ApplicationRead]
    total: int
    page: int
    page_size: int

class StatusChange(BaseModel):
    status: ApplicationStatus


class StatusHistoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    from_status: ApplicationStatus | None
    to_status: ApplicationStatus
    changed_at: datetime


class ApplicationDetail(ApplicationRead):
    history: list[StatusHistoryRead]
    notes: list[NoteRead]