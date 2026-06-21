from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field

from app.models.enums.ticket_category import TicketCategory
from app.models.enums.ticket_priority import TicketPriority
from app.models.enums.ticket_status import TicketStatus


# ─── Request Schemas ──────────────────────────────────────────────────────────


class TicketCreate(BaseModel):
    """Schema for creating a new support ticket."""

    customer_name: str = Field(
        ..., min_length=1, max_length=255, description="Full name of the customer"
    )
    customer_email: EmailStr = Field(
        ..., description="Customer's email address"
    )
    subject: str = Field(
        ..., min_length=1, max_length=500, description="Ticket subject line"
    )
    description: str = Field(
        ..., min_length=1, description="Detailed description of the issue"
    )
    priority: TicketPriority = Field(
        default=TicketPriority.MEDIUM, description="Ticket priority level"
    )
    category: TicketCategory = Field(
        ..., description="Ticket category for routing"
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "customer_name": "Jane Doe",
                    "customer_email": "jane@example.com",
                    "subject": "Cannot login to dashboard",
                    "description": "Getting 403 error when trying to access the main dashboard after password reset.",
                    "priority": "HIGH",
                    "category": "TECHNICAL",
                }
            ]
        }
    }


class TicketStatusUpdate(BaseModel):
    """Schema for updating ticket status."""

    status: TicketStatus = Field(..., description="New status for the ticket")
    notes: Optional[str] = Field(
        default=None, max_length=1000, description="Optional notes about the status change"
    )
    performed_by: Optional[str] = Field(
        default=None, max_length=255, description="Name/ID of person making the change"
    )


class TicketAssign(BaseModel):
    """Schema for assigning a ticket to an agent."""

    agent_id: str = Field(..., description="ID of the agent to assign")
    notes: Optional[str] = Field(default=None, max_length=1000)


# ─── Response Schemas ─────────────────────────────────────────────────────────


class TicketEventResponse(BaseModel):
    """Response schema for a ticket event."""

    id: str
    ticket_id: str
    event_type: str
    old_value: Optional[str] = None
    new_value: Optional[str] = None
    performed_by: Optional[str] = None
    notes: Optional[str] = None
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class TicketResponse(BaseModel):
    """Response schema for a ticket."""

    id: str
    customer_name: str
    customer_email: str
    subject: str
    description: str
    priority: TicketPriority
    category: TicketCategory
    status: TicketStatus
    assigned_agent_id: Optional[str] = None
    ai_summary: Optional[str] = None
    ai_suggested_priority: Optional[str] = None
    is_spam: Optional[bool] = None
    department: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class TicketDetailResponse(TicketResponse):
    """Extended ticket response including event history."""

    events: list[TicketEventResponse] = []

    model_config = {"from_attributes": True}


# ─── Filter Schemas ───────────────────────────────────────────────────────────


class TicketFilter(BaseModel):
    """Query parameters for filtering ticket lists."""

    status: Optional[TicketStatus] = None
    priority: Optional[TicketPriority] = None
    category: Optional[TicketCategory] = None
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=10, ge=1, le=100)
