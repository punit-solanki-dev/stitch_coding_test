from datetime import datetime, timezone
from typing import Optional

from sqlmodel import Field, SQLModel


def utc_now() -> datetime:
    """Return the current UTC datetime."""
    return datetime.now(timezone.utc)


class AuditableBaseModel(SQLModel):
    """Base model with audit timestamps for all database entities."""

    created_at: Optional[datetime] = Field(
        default_factory=utc_now,
        sa_column_kwargs={"nullable": False},
    )
    updated_at: Optional[datetime] = Field(
        default_factory=utc_now,
        sa_column_kwargs={"nullable": False, "onupdate": utc_now},
    )
