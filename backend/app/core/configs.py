import json
import logging
import os
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

from pydantic import field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    PROJECT_NAME: str = "Support Ticket System"
    PROJECT_DESCRIPTION: str = (
        "A backend service for managing customer support tickets with async processing."
    )
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    ENV: str = "local"

    @field_validator("ENV", mode="before")
    @classmethod
    def _validate_env(cls, value: str) -> str:
        if isinstance(value, str):
            normalised = value.strip().lower()
            if normalised in {"local", "stage", "prod"}:
                return normalised
        raise ValueError("ENV must be one of: local, stage, prod")

    LOG_LEVEL: str = "INFO"
    LOG_DIRECTORY: str = "logs"
    LOG_FILE_NAME: str = "app.log"

    # CORS settings
    CORS_ORIGINS: Union[List[str], str] = ["http://localhost:5173", "http://localhost:3000"]

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> List[str]:
        if isinstance(v, str):
            v = v.strip()
            if v.startswith("[") and v.endswith("]"):
                return json.loads(v)
            return [item.strip() for item in v.split(",") if item.strip()]
        if isinstance(v, list):
            return v
        raise ValueError("CORS_ORIGINS must be a list or a comma-separated string")

    @field_validator("LOG_LEVEL", mode="before")
    @classmethod
    def _validate_log_level(cls, value: str) -> str:
        if isinstance(value, str):
            normalised = value.strip().upper()
            if normalised in {"CRITICAL", "ERROR", "WARNING", "INFO", "DEBUG", "NOTSET"}:
                return normalised
        raise ValueError("LOG_LEVEL must be a valid logging level name")

    # Database settings
    DB_USERNAME: str = "postgres"
    DB_PASSWORD: str = "postgres"
    DB_HOST: str = "db"
    DB_PORT: int = 5432
    DB_NAME: str = "support_tickets"
    DB_PREFIX: str = "postgresql"

    # Redis settings
    REDIS_URL: Optional[str] = "redis://redis:6379"

    # Gemini AI settings
    GEMINI_API_KEY: Optional[str] = None

    model_config = SettingsConfigDict(
        env_file=f".env.{os.getenv('ENV', 'local')}",
        case_sensitive=True,
    )


settings = Settings()  # type: ignore
