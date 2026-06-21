import logging

from sqlmodel import Session

from app.core.session import engine
from app.models.ticket import Ticket
from app.models.ticket_event import TicketEvent
from app.models.enums.event_type import EventType
from app.services.ai_service import AIService

logger = logging.getLogger(__name__)

ai_service = AIService()


def process_ticket(payload: dict) -> None:
    """Process a ticket through the AI pipeline.

    Steps:
    1. Generate automatic summary
    2. Detect spam
    3. Suggest priority
    4. Suggest department routing

    Results are stored directly on the ticket record.
    """
    ticket_id = payload.get("ticket_id")
    subject = payload.get("subject", "")
    description = payload.get("description", "")
    category = payload.get("category", "GENERAL")

    logger.info(f"Processing ticket {ticket_id}")

    with Session(engine) as session:
        ticket = session.get(Ticket, ticket_id)
        if not ticket:
            logger.error(f"Ticket {ticket_id} not found, skipping processing")
            return

        # Analyze ticket using the unified AI pipeline method (single API call)
        try:
            analysis = ai_service.analyze_ticket(subject, description, category)
            ticket.ai_summary = analysis.get("summary")
            ticket.is_spam = analysis.get("is_spam", False)
            ticket.ai_suggested_priority = analysis.get("suggested_priority", "MEDIUM")
            ticket.department = analysis.get("department", "General Support")

            logger.info(f"AI Analysis completed for ticket {ticket_id}: summary={bool(ticket.ai_summary)}, spam={ticket.is_spam}, priority={ticket.ai_suggested_priority}, dept={ticket.department}")

            if ticket.is_spam:
                logger.warning(f"Ticket {ticket_id} flagged as spam")
                event = TicketEvent(
                    ticket_id=ticket_id,
                    event_type=EventType.SPAM_DETECTED,
                    new_value="true",
                    performed_by="AI Worker",
                    notes="Ticket flagged as potential spam by AI analysis",
                )
                session.add(event)
        except Exception as e:
            logger.error(f"AI ticket analysis failed for {ticket_id}: {e}", exc_info=True)

        # Record AI processing event
        event = TicketEvent(
            ticket_id=ticket_id,
            event_type=EventType.AI_PROCESSED,
            new_value=f"summary={bool(ticket.ai_summary)}, spam={ticket.is_spam}, priority={ticket.ai_suggested_priority}, dept={ticket.department}",
            performed_by="AI Worker",
            notes="Ticket processed by AI pipeline",
        )
        session.add(event)
        session.commit()

        # Publish finished event to Redis Pub/Sub channel
        try:
            from app.core.redis_client import RedisClient
            redis_client = RedisClient()
            redis_client.publish("ticket_updates", {
                "ticket_id": str(ticket_id),
                "event": "AI_PROCESSED",
                "data": {
                    "ai_summary": ticket.ai_summary,
                    "is_spam": ticket.is_spam,
                    "ai_suggested_priority": ticket.ai_suggested_priority,
                    "department": ticket.department
                }
            })
        except Exception as pub_err:
            logger.error(f"Failed to publish AI_PROCESSED event to Redis: {pub_err}")

        logger.info(f"Completed AI processing for ticket {ticket_id}")


# Task dispatch map
TASK_HANDLERS = {
    "process_ticket": process_ticket,
}
