from datetime import datetime, timezone
from typing import Optional

from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse


class AppException(HTTPException):
    """Application-specific HTTP exception with structured error payload."""

    def __init__(
        self,
        status_code: int,
        error: str,
        message: str,
    ):
        self.error = error
        self.timestamp = datetime.now(timezone.utc).isoformat()
        super().__init__(status_code=status_code, detail=message)


async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
    """Global exception handler for AppException."""
    payload = {
        "success": False,
        "error": exc.error,
        "message": exc.detail,
        "path": str(request.url.path),
        "timestamp": exc.timestamp,
    }
    return JSONResponse(status_code=exc.status_code, content=payload)
