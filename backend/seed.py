"""Seed script to populate the database with test data.

Usage:
    uv run python seed.py
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlmodel import Session, select

from app.core.session import engine, init_db
from app.models.agent import Agent
from app.models.ticket import Ticket
from app.models.ticket_event import TicketEvent
from app.models.enums.ticket_status import TicketStatus
from app.models.enums.ticket_priority import TicketPriority
from app.models.enums.ticket_category import TicketCategory
from app.models.enums.event_type import EventType


SEED_AGENTS = [
    {"name": "Alice Johnson", "email": "alice@support.com", "department": "Engineering"},
    {"name": "Bob Williams", "email": "bob@support.com", "department": "Billing"},
    {"name": "Carol Martinez", "email": "carol@support.com", "department": "Customer Success"},
    {"name": "David Lee", "email": "david@support.com", "department": "Product"},
]

SEED_TICKETS = [
    {
        "customer_name": "Jane Doe",
        "customer_email": "jane@example.com",
        "subject": "Cannot access dashboard after password reset",
        "description": "After resetting my password, I get a 403 Forbidden error when trying to access the main dashboard. I've tried clearing cookies and using incognito mode but the issue persists.",
        "priority": TicketPriority.HIGH,
        "category": TicketCategory.TECHNICAL,
        "status": TicketStatus.OPEN,
    },
    {
        "customer_name": "John Smith",
        "customer_email": "john@example.com",
        "subject": "Billing discrepancy on last invoice",
        "description": "My June invoice shows a charge of $299 but my plan is $199/month. I believe I was overcharged for this billing cycle. Please review and correct.",
        "priority": TicketPriority.MEDIUM,
        "category": TicketCategory.BILLING,
        "status": TicketStatus.IN_PROGRESS,
    },
    {
        "customer_name": "Emily Chen",
        "customer_email": "emily@example.com",
        "subject": "Feature request: Dark mode support",
        "description": "It would be great to have a dark mode option in the web application. Many users work late hours and the bright white interface can be straining on the eyes.",
        "priority": TicketPriority.LOW,
        "category": TicketCategory.FEATURE_REQUEST,
        "status": TicketStatus.OPEN,
    },
    {
        "customer_name": "Michael Brown",
        "customer_email": "michael@example.com",
        "subject": "Critical: Application crashes on file upload",
        "description": "The application crashes consistently when uploading files larger than 10MB. This is blocking our team's workflow as we need to upload reports daily. Error: 'Internal Server Error 500'. This is urgent.",
        "priority": TicketPriority.CRITICAL,
        "category": TicketCategory.BUG_REPORT,
        "status": TicketStatus.OPEN,
    },
    {
        "customer_name": "Sarah Wilson",
        "customer_email": "sarah@example.com",
        "subject": "How to export data as CSV?",
        "description": "I'm looking for a way to export my data as a CSV file. I checked the documentation but couldn't find instructions. Could you guide me through the process?",
        "priority": TicketPriority.LOW,
        "category": TicketCategory.GENERAL,
        "status": TicketStatus.RESOLVED,
    },
    {
        "customer_name": "Tom Garcia",
        "customer_email": "tom@example.com",
        "subject": "Account locked after multiple login attempts",
        "description": "My account seems to be locked after I tried logging in with the wrong password a few times. I've since reset my password but still cannot log in. Please unlock my account.",
        "priority": TicketPriority.HIGH,
        "category": TicketCategory.ACCOUNT,
        "status": TicketStatus.IN_PROGRESS,
    },
    {
        "customer_name": "Lisa Anderson",
        "customer_email": "lisa@example.com",
        "subject": "API rate limiting is too aggressive",
        "description": "We're hitting rate limits on the API even though we're well within our plan's quota. Our integrations are failing during peak hours. Can the limits be reviewed?",
        "priority": TicketPriority.HIGH,
        "category": TicketCategory.TECHNICAL,
        "status": TicketStatus.OPEN,
    },
    {
        "customer_name": "Robert Taylor",
        "customer_email": "robert@example.com",
        "subject": "Refund request for unused subscription months",
        "description": "I canceled my annual subscription after 3 months. I'd like a refund for the remaining 9 months. Order ID: ORD-2024-5678.",
        "priority": TicketPriority.MEDIUM,
        "category": TicketCategory.BILLING,
        "status": TicketStatus.CLOSED,
    },
]


def seed():
    """Insert seed data into the database."""
    init_db()

    with Session(engine) as session:
        # Check if already seeded
        existing_agents = session.exec(select(Agent)).first()
        if existing_agents:
            print("Database already contains data. Skipping seed.")
            return

        # Create agents
        agents = []
        for agent_data in SEED_AGENTS:
            agent = Agent(**agent_data)
            session.add(agent)
            agents.append(agent)
        session.flush()

        print(f"Created {len(agents)} agents")

        # Create tickets
        for i, ticket_data in enumerate(SEED_TICKETS):
            ticket = Ticket(**ticket_data)

            # Assign some tickets to agents
            if i < len(agents):
                ticket.assigned_agent_id = agents[i % len(agents)].id

            session.add(ticket)
            session.flush()

            # Create initial event
            event = TicketEvent(
                ticket_id=ticket.id,
                event_type=EventType.CREATED,
                new_value=ticket.status.value,
                performed_by=ticket.customer_name,
                notes=f"Ticket created with priority {ticket.priority.value}",
            )
            session.add(event)

        session.commit()
        print(f"Created {len(SEED_TICKETS)} tickets with events")
        print("Seed completed successfully!")


if __name__ == "__main__":
    seed()
