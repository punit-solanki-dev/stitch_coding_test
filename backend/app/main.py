import logging
import time
import json

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse, JSONResponse

from app.api.v1.api import api_router
from app.core.configs import settings
from app.core.logging_config import setup_logging
from app.core.session import init_db
from app.schemas.exceptions import AppException, app_exception_handler

setup_logging()
logger = logging.getLogger("app.api")


# Initialize DB connection
init_db()

app = FastAPI(
    title=settings.PROJECT_NAME,
    description=settings.PROJECT_DESCRIPTION,
    version=settings.VERSION,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url=f"{settings.API_V1_STR}/docs",
    redoc_url=f"{settings.API_V1_STR}/redoc",
    openapi_tags=[
        {
            "name": "Tickets",
            "description": "Endpoints for managing customer support tickets",
        },
        {
            "name": "Agents",
            "description": "Endpoints for managing support agents",
        },
        {
            "name": "Health",
            "description": "Application health check endpoints",
        },
    ],
)

print(f"Starting {settings.ENV} environment")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(api_router)

from fastapi import WebSocket, WebSocketDisconnect
from app.core.ws_manager import ws_manager

@app.on_event("startup")
async def startup_event():
    await ws_manager.start_redis_listener()

@app.websocket("/api/v1/ws")
async def websocket_endpoint(websocket: WebSocket):
    await ws_manager.connect(websocket)
    try:
        while True:
            # Keep connection alive by reading message (if any) or wait
            _ = await websocket.receive_text()
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
    except Exception as ws_err:
        logger.warning(f"WebSocket connection error: {ws_err}")
        ws_manager.disconnect(websocket)

# Register custom exception handler
app.add_exception_handler(AppException, app_exception_handler)


@app.get("/", include_in_schema=False)
async def redirect_to_docs():
    """Redirect root URL to API documentation."""
    return RedirectResponse(url=f"{settings.API_V1_STR}/docs")


@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint."""
    return {"status": "ok", "version": settings.VERSION, "env": settings.ENV}


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Middleware to log all incoming requests and their duration."""
    start_time = time.perf_counter()

    common_extra = {
        "method": request.method,
        "path": str(request.url.path),
        "query_params": str(request.query_params),
    }

    logger.info(f"Request: {json.dumps(common_extra)}")

    try:
        response = await call_next(request)
    except Exception:
        logger.exception(
            "Unhandled exception",
            extra={
                **common_extra,
                "duration_ms": round((time.perf_counter() - start_time) * 1000, 2),
            },
        )
        raise

    duration_ms = round((time.perf_counter() - start_time) * 1000, 2)

    if response.status_code >= 500:
        logger.error(
            "Server error",
            extra={**common_extra, "status_code": response.status_code, "duration_ms": duration_ms},
        )
    else:
        logger.info(
            "Request completed",
            extra={**common_extra, "status_code": response.status_code, "duration_ms": duration_ms},
        )

    return response
