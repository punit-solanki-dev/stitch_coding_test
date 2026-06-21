import logging
import math
from typing import Optional

from sqlmodel import Session, select, func, col

from app.core.redis_client import RedisClient
from app.models.agent import Agent
from app.models.ticket import Ticket
from app.models.ticket_event import TicketEvent
from app.models.enums.event_type import EventType
from app.models.enums.ticket_category import TicketCategory
from app.models.enums.ticket_priority import TicketPriority
from app.models.enums.ticket_status import TicketStatus, VALID_STATUS_TRANSITIONS
from app.schemas.common import PaginatedResponse, PaginationMeta
from app.schemas.exceptions import AppException
from app.schemas.ticket import (
    TicketAssign,
    TicketCreate,
    TicketDetailResponse,
    TicketFilter,
    TicketResponse,
    TicketStatusUpdate,
)

logger = logging.getLogger(__name__)


class TicketService:
    """Service layer for ticket operations."""

    def __init__(self, session: Session):
        self.session = session
        self.redis = RedisClient()

    # ─── CREATE ────────────────────────────────────────────────────────────

    def create_ticket(self, data: TicketCreate) -> Ticket:
        """Create a new support ticket and enqueue it for async processing."""
        ticket = Ticket(
            customer_name=data.customer_name,
            customer_email=data.customer_email,
            subject=data.subject,
            description=data.description,
            priority=data.priority,
            category=data.category,
            status=TicketStatus.OPEN,
        )

        self.session.add(ticket)

        # Record creation event
        event = TicketEvent(
            ticket_id=ticket.id,
            event_type=EventType.CREATED,
            new_value=TicketStatus.OPEN.value,
            performed_by=data.customer_name,
            notes=f"Ticket created with priority {data.priority.value}",
        )
        self.session.add(event)
        self.session.commit()
        self.session.refresh(ticket)

        # Enqueue for async AI processing
        try:
            self.redis.enqueue("process_ticket", {
                "ticket_id": ticket.id,
                "subject": ticket.subject,
                "description": ticket.description,
                "category": ticket.category.value,
                "priority": ticket.priority.value,
            })
            # Publish started event to Redis Pub/Sub channel
            self.redis.publish("ticket_updates", {
                "ticket_id": str(ticket.id),
                "event": "AI_PROCESSING_STARTED",
                "data": {
                    "subject": ticket.subject,
                    "customer_name": ticket.customer_name
                }
            })
        except Exception as e:
            logger.warning(f"Failed to enqueue or publish ticket {ticket.id} for processing: {e}")

        logger.info(f"Created ticket {ticket.id} for {data.customer_email}")
        return ticket

    # ─── READ ──────────────────────────────────────────────────────────────

    def get_ticket(self, ticket_id: str) -> Ticket:
        """Retrieve a ticket by ID, raising 404 if not found."""
        ticket = self.session.get(Ticket, ticket_id)
        if not ticket:
            raise AppException(
                status_code=404,
                error="TICKET_NOT_FOUND",
                message=f"Ticket with ID '{ticket_id}' not found",
            )
        return ticket

    def get_ticket_with_events(self, ticket_id: str) -> Ticket:
        """Retrieve a ticket with its event history."""
        ticket = self.get_ticket(ticket_id)
        # Eagerly load events
        _ = ticket.events
        return ticket

    def list_tickets(self, filters: TicketFilter) -> PaginatedResponse[TicketResponse]:
        """List tickets with pagination and optional filters."""
        query = select(Ticket)

        # Apply filters
        if filters.status:
            query = query.where(Ticket.status == filters.status)
        if filters.priority:
            query = query.where(Ticket.priority == filters.priority)
        if filters.category:
            query = query.where(Ticket.category == filters.category)

        # Count total
        count_query = select(func.count()).select_from(query.subquery())
        total_count = self.session.exec(count_query).one()

        # Paginate
        offset = (filters.page - 1) * filters.page_size
        query = query.order_by(col(Ticket.created_at).desc())
        query = query.offset(offset).limit(filters.page_size)

        tickets = self.session.exec(query).all()
        total_pages = math.ceil(total_count / filters.page_size) if total_count > 0 else 0

        pagination = PaginationMeta(
            page=filters.page,
            page_size=filters.page_size,
            total_count=total_count,
            total_pages=total_pages,
            has_next=filters.page < total_pages,
            has_prev=filters.page > 1,
        )

        return PaginatedResponse(
            data=[TicketResponse.model_validate(t) for t in tickets],
            pagination=pagination,
        )

    # ─── UPDATE STATUS ─────────────────────────────────────────────────────

    def update_ticket_status(self, ticket_id: str, data: TicketStatusUpdate) -> Ticket:
        """Update ticket status with validation of allowed state transitions."""
        ticket = self.get_ticket(ticket_id)
        old_status = ticket.status

        # Validate state transition
        allowed = VALID_STATUS_TRANSITIONS.get(old_status, [])
        if data.status not in allowed:
            raise AppException(
                status_code=422,
                error="INVALID_STATUS_TRANSITION",
                message=(
                    f"Cannot transition from '{old_status.value}' to '{data.status.value}'. "
                    f"Allowed transitions: {[s.value for s in allowed]}"
                ),
            )

        ticket.status = data.status

        # Record status change event
        event = TicketEvent(
            ticket_id=ticket.id,
            event_type=EventType.STATUS_CHANGED,
            old_value=old_status.value,
            new_value=data.status.value,
            performed_by=data.performed_by,
            notes=data.notes,
        )
        self.session.add(event)
        self.session.commit()
        self.session.refresh(ticket)

        logger.info(
            f"Ticket {ticket_id} status: {old_status.value} → {data.status.value}"
        )
        return ticket

    # ─── ASSIGN ────────────────────────────────────────────────────────────

    def assign_ticket(self, ticket_id: str, data: TicketAssign) -> Ticket:
        """Assign a ticket to a support agent."""
        ticket = self.get_ticket(ticket_id)

        # Verify agent exists
        agent = self.session.get(Agent, data.agent_id)
        if not agent:
            raise AppException(
                status_code=404,
                error="AGENT_NOT_FOUND",
                message=f"Agent with ID '{data.agent_id}' not found",
            )

        old_agent_id = ticket.assigned_agent_id
        ticket.assigned_agent_id = data.agent_id

        # Record assignment event
        event = TicketEvent(
            ticket_id=ticket.id,
            event_type=EventType.ASSIGNED,
            old_value=old_agent_id,
            new_value=data.agent_id,
            performed_by=agent.name,
            notes=data.notes or f"Assigned to {agent.name}",
        )
        self.session.add(event)
        self.session.commit()
        self.session.refresh(ticket)

        logger.info(f"Ticket {ticket_id} assigned to agent {agent.name}")
        return ticket

    # ─── STATS ─────────────────────────────────────────────────────────────

    def get_stats(self) -> dict:
        """Get ticket statistics for dashboard."""
        total = self.session.exec(select(func.count(Ticket.id))).one()
        open_count = self.session.exec(
            select(func.count(Ticket.id)).where(Ticket.status == TicketStatus.OPEN)
        ).one()
        in_progress = self.session.exec(
            select(func.count(Ticket.id)).where(Ticket.status == TicketStatus.IN_PROGRESS)
        ).one()
        resolved = self.session.exec(
            select(func.count(Ticket.id)).where(Ticket.status == TicketStatus.RESOLVED)
        ).one()
        closed = self.session.exec(
            select(func.count(Ticket.id)).where(Ticket.status == TicketStatus.CLOSED)
        ).one()
        spam = self.session.exec(
            select(func.count(Ticket.id)).where(Ticket.is_spam == True)
        ).one()

        return {
            "total": total,
            "open": open_count,
            "in_progress": in_progress,
            "resolved": resolved,
            "closed": closed,
            "spam_detected": spam,
        }
