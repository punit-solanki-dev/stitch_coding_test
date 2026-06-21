from typing import Optional
from uuid import uuid4

from sqlmodel import Column, Enum, Field, Relationship, SQLModel

from app.models.base import AuditableBaseModel
from app.models.enums.ticket_category import TicketCategory
from app.models.enums.ticket_priority import TicketPriority
from app.models.enums.ticket_status import TicketStatus


class Ticket(AuditableBaseModel, table=True):
    """Support ticket raised by a customer."""

    __tablename__ = "tickets"

    id: Optional[str] = Field(default_factory=lambda: str(uuid4()), primary_key=True)
    customer_name: str = Field(max_length=255, nullable=False, index=True)
    customer_email: str = Field(max_length=255, nullable=False, index=True)
    subject: str = Field(max_length=500, nullable=False)
    description: str = Field(nullable=False)

    priority: TicketPriority = Field(
        default=TicketPriority.MEDIUM,
        sa_column=Column(Enum(TicketPriority), nullable=False, index=True),
    )
    category: TicketCategory = Field(
        sa_column=Column(Enum(TicketCategory), nullable=False, index=True),
    )
    status: TicketStatus = Field(
        default=TicketStatus.OPEN,
        sa_column=Column(Enum(TicketStatus), nullable=False, index=True),
    )

    # Agent assignment
    assigned_agent_id: Optional[str] = Field(default=None, foreign_key="agents.id")

    # AI-generated fields (populated by background worker)
    ai_summary: Optional[str] = Field(default=None)
    ai_suggested_priority: Optional[str] = Field(default=None)
    is_spam: Optional[bool] = Field(default=None)
    department: Optional[str] = Field(default=None)

    # Relationships
    events: list["TicketEvent"] = Relationship(back_populates="ticket")
    assigned_agent: Optional["Agent"] = Relationship(back_populates="tickets")


# Avoid circular imports
from app.models.ticket_event import TicketEvent  # noqa: E402
from app.models.agent import Agent  # noqa: E402
