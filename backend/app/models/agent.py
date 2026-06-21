from typing import Optional
from uuid import uuid4

from sqlmodel import Field, Relationship, SQLModel

from app.models.base import AuditableBaseModel


class Agent(AuditableBaseModel, table=True):
    """Support agent who handles tickets."""

    __tablename__ = "agents"

    id: Optional[str] = Field(default_factory=lambda: str(uuid4()), primary_key=True)
    name: str = Field(max_length=255, nullable=False)
    email: str = Field(max_length=255, nullable=False, unique=True, index=True)
    department: Optional[str] = Field(default=None, max_length=100)
    is_active: bool = Field(default=True)

    # Relationship
    tickets: list["Ticket"] = Relationship(back_populates="assigned_agent")


from app.models.ticket import Ticket  # noqa: E402
