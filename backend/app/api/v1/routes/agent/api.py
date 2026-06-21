from fastapi import APIRouter, Depends
from sqlmodel import Session

from app.core.dependencies import get_db_session
from app.schemas.agent import AgentCreate, AgentResponse, AgentUpdate
from app.schemas.common import APIResponse
from app.services.agent_service import AgentService

router = APIRouter(prefix="/agents", tags=["Agents"])


@router.post(
    "",
    response_model=APIResponse[AgentResponse],
    status_code=201,
    summary="Create a new agent",
    description="Register a new support agent in the system.",
)
def create_agent(
    data: AgentCreate,
    session: Session = Depends(get_db_session),
):
    service = AgentService(session)
    agent = service.create_agent(data)
    return APIResponse(
        success=True,
        message="Agent created successfully",
        data=AgentResponse.model_validate(agent),
    )


@router.get(
    "",
    response_model=APIResponse[list[AgentResponse]],
    summary="List all agents",
    description="Retrieve all registered support agents.",
)
def list_agents(session: Session = Depends(get_db_session)):
    service = AgentService(session)
    agents = service.list_agents()
    return APIResponse(
        success=True,
        message="OK",
        data=[AgentResponse.model_validate(a) for a in agents],
    )


@router.get(
    "/{agent_id}",
    response_model=APIResponse[AgentResponse],
    summary="Get agent details",
    description="Retrieve agent details by ID.",
)
def get_agent(
    agent_id: str,
    session: Session = Depends(get_db_session),
):
    service = AgentService(session)
    agent = service.get_agent(agent_id)
    return APIResponse(
        success=True,
        message="OK",
        data=AgentResponse.model_validate(agent),
    )


@router.patch(
    "/{agent_id}",
    response_model=APIResponse[AgentResponse],
    summary="Update agent",
    description="Update agent details such as name, department, or active status.",
)
def update_agent(
    agent_id: str,
    data: AgentUpdate,
    session: Session = Depends(get_db_session),
):
    service = AgentService(session)
    agent = service.update_agent(agent_id, data)
    return APIResponse(
        success=True,
        message="Agent updated successfully",
        data=AgentResponse.model_validate(agent),
    )


@router.delete(
    "/{agent_id}",
    response_model=APIResponse,
    summary="Deactivate agent",
    description="Soft-delete an agent by setting them as inactive.",
)
def delete_agent(
    agent_id: str,
    session: Session = Depends(get_db_session),
):
    service = AgentService(session)
    service.delete_agent(agent_id)
    return APIResponse(success=True, message="Agent deactivated successfully")
