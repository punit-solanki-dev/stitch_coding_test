from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlmodel import Session

from app.core.dependencies import get_db_session
from app.models.enums.ticket_category import TicketCategory
from app.models.enums.ticket_priority import TicketPriority
from app.models.enums.ticket_status import TicketStatus
from app.schemas.common import APIResponse, PaginatedResponse
from app.schemas.ticket import (
    TicketAssign,
    TicketCreate,
    TicketDetailResponse,
    TicketFilter,
    TicketResponse,
    TicketStatusUpdate,
)
from app.services.ticket_service import TicketService

router = APIRouter(prefix="/tickets", tags=["Tickets"])


@router.post(
    "",
    response_model=APIResponse[TicketResponse],
    status_code=201,
    summary="Create a new support ticket",
    description="Allows a customer to submit a new support ticket. The ticket is enqueued for AI processing (summary, spam detection, priority suggestion).",
)
def create_ticket(
    data: TicketCreate,
    session: Session = Depends(get_db_session),
):
    service = TicketService(session)
    ticket = service.create_ticket(data)
    return APIResponse(
        success=True,
        message="Ticket created successfully",
        data=TicketResponse.model_validate(ticket),
    )


@router.get(
    "",
    response_model=PaginatedResponse[TicketResponse],
    summary="List all tickets",
    description="Retrieve a paginated list of tickets with optional filtering by status, priority, and category.",
)
def list_tickets(
    status: Optional[TicketStatus] = Query(default=None, description="Filter by ticket status"),
    priority: Optional[TicketPriority] = Query(default=None, description="Filter by priority"),
    category: Optional[TicketCategory] = Query(default=None, description="Filter by category"),
    page: int = Query(default=1, ge=1, description="Page number"),
    page_size: int = Query(default=10, ge=1, le=100, description="Items per page"),
    session: Session = Depends(get_db_session),
):
    filters = TicketFilter(
        status=status,
        priority=priority,
        category=category,
        page=page,
        page_size=page_size,
    )
    service = TicketService(session)
    return service.list_tickets(filters)


@router.get(
    "/stats",
    response_model=APIResponse[dict],
    summary="Get ticket statistics",
    description="Returns aggregated ticket counts by status for the dashboard.",
)
def get_ticket_stats(session: Session = Depends(get_db_session)):
    service = TicketService(session)
    stats = service.get_stats()
    return APIResponse(success=True, message="OK", data=stats)


@router.get(
    "/{ticket_id}",
    response_model=APIResponse[TicketDetailResponse],
    summary="Get ticket details",
    description="Retrieve full ticket details including event history by ticket ID.",
)
def get_ticket(
    ticket_id: str,
    session: Session = Depends(get_db_session),
):
    service = TicketService(session)
    ticket = service.get_ticket_with_events(ticket_id)
    return APIResponse(
        success=True,
        message="OK",
        data=TicketDetailResponse.model_validate(ticket),
    )


@router.patch(
    "/{ticket_id}/status",
    response_model=APIResponse[TicketResponse],
    summary="Update ticket status",
    description="Change the ticket status through predefined states. Invalid transitions are rejected with a 422 error.",
)
def update_ticket_status(
    ticket_id: str,
    data: TicketStatusUpdate,
    session: Session = Depends(get_db_session),
):
    service = TicketService(session)
    ticket = service.update_ticket_status(ticket_id, data)
    return APIResponse(
        success=True,
        message=f"Ticket status updated to {data.status.value}",
        data=TicketResponse.model_validate(ticket),
    )


@router.patch(
    "/{ticket_id}/assign",
    response_model=APIResponse[TicketResponse],
    summary="Assign ticket to agent",
    description="Assign a support ticket to a specific agent.",
)
def assign_ticket(
    ticket_id: str,
    data: TicketAssign,
    session: Session = Depends(get_db_session),
):
    service = TicketService(session)
    ticket = service.assign_ticket(ticket_id, data)
    return APIResponse(
        success=True,
        message="Ticket assigned successfully",
        data=TicketResponse.model_validate(ticket),
    )
