import logging
from typing import Optional

from sqlmodel import Session, select

from app.models.agent import Agent
from app.schemas.agent import AgentCreate, AgentUpdate
from app.schemas.exceptions import AppException

logger = logging.getLogger(__name__)


class AgentService:
    """Service layer for agent operations."""

    def __init__(self, session: Session):
        self.session = session

    def create_agent(self, data: AgentCreate) -> Agent:
        """Create a new support agent."""
        # Check for duplicate email
        existing = self.session.exec(
            select(Agent).where(Agent.email == data.email)
        ).first()
        if existing:
            raise AppException(
                status_code=409,
                error="AGENT_EMAIL_EXISTS",
                message=f"An agent with email '{data.email}' already exists",
            )

        agent = Agent(
            name=data.name,
            email=data.email,
            department=data.department,
        )
        self.session.add(agent)
        self.session.commit()
        self.session.refresh(agent)

        logger.info(f"Created agent {agent.id}: {agent.name}")
        return agent

    def get_agent(self, agent_id: str) -> Agent:
        """Retrieve an agent by ID."""
        agent = self.session.get(Agent, agent_id)
        if not agent:
            raise AppException(
                status_code=404,
                error="AGENT_NOT_FOUND",
                message=f"Agent with ID '{agent_id}' not found",
            )
        return agent

    def list_agents(self) -> list[Agent]:
        """List all agents."""
        agents = self.session.exec(
            select(Agent).order_by(Agent.name)
        ).all()
        return list(agents)

    def update_agent(self, agent_id: str, data: AgentUpdate) -> Agent:
        """Update an existing agent."""
        agent = self.get_agent(agent_id)

        if data.name is not None:
            agent.name = data.name
        if data.department is not None:
            agent.department = data.department
        if data.is_active is not None:
            agent.is_active = data.is_active

        self.session.commit()
        self.session.refresh(agent)

        logger.info(f"Updated agent {agent_id}")
        return agent

    def delete_agent(self, agent_id: str) -> None:
        """Soft-delete an agent by deactivating them."""
        agent = self.get_agent(agent_id)
        agent.is_active = False
        self.session.commit()
        logger.info(f"Deactivated agent {agent_id}")
