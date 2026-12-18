import enum

from sqlalchemy import Enum


class ApplicationStatus(str, enum.Enum):
    APPLIED = "applied"
    INTERVIEW = "interview"
    OFFER = "offer"
    REJECTED = "rejected"
    WITHDRAWN = "withdrawn"


def status_type() -> Enum:
    """Stored as VARCHAR holding the lowercase values above."""
    return Enum(
        ApplicationStatus,
        name="application_status",
        native_enum=False,
        length=20,
        values_callable=lambda e: [member.value for member in e],
    )
