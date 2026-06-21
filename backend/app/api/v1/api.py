from fastapi import APIRouter

from app.core.configs import settings
from app.api.v1.routes.ticket.api import router as ticket_router
from app.api.v1.routes.agent.api import router as agent_router

api_router = APIRouter(prefix=settings.API_V1_STR)

api_router.include_router(ticket_router)
api_router.include_router(agent_router)
