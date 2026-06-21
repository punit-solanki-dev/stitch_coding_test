from typing import Optional
from uuid import uuid4

from sqlmodel import Column, Enum, Field, Relationship, SQLModel

from app.models.base import AuditableBaseModel
from app.models.enums.event_type import EventType


class TicketEvent(AuditableBaseModel, table=True):
    """Audit trail entry for ticket lifecycle changes."""

    __tablename__ = "ticket_events"

    id: Optional[str] = Field(default_factory=lambda: str(uuid4()), primary_key=True)
    ticket_id: str = Field(foreign_key="tickets.id", nullable=False, index=True)

    event_type: EventType = Field(
        sa_column=Column(Enum(EventType), nullable=False),
    )

    old_value: Optional[str] = Field(default=None)
    new_value: Optional[str] = Field(default=None)
    performed_by: Optional[str] = Field(default=None, max_length=255)
    notes: Optional[str] = Field(default=None)

    # Relationship
    ticket: Optional["Ticket"] = Relationship(back_populates="events")


from app.models.ticket import Ticket  # noqa: E402
