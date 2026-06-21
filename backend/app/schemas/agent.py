from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


class AgentCreate(BaseModel):
    """Schema for creating a new support agent."""

    name: str = Field(..., min_length=1, max_length=255, description="Agent's full name")
    email: EmailStr = Field(..., description="Agent's email address")
    department: Optional[str] = Field(
        default=None, max_length=100, description="Agent's department"
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "name": "John Smith",
                    "email": "john.smith@support.com",
                    "department": "Technical",
                }
            ]
        }
    }


class AgentUpdate(BaseModel):
    """Schema for updating an agent."""

    name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    department: Optional[str] = Field(default=None, max_length=100)
    is_active: Optional[bool] = None


class AgentResponse(BaseModel):
    """Response schema for an agent."""

    id: str
    name: str
    email: str
    department: Optional[str] = None
    is_active: bool
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}
