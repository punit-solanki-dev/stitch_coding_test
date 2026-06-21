import json
import logging
import logging.config
import sys
from pathlib import Path
from datetime import datetime, timezone
from typing import Any, Dict

from app.core.configs import settings

_LOGGING_CONFIGURED = False

_STANDARD_ATTRS = {
    "name", "msg", "args", "levelname", "levelno", "pathname", "filename",
    "module", "exc_info", "exc_text", "stack_info", "lineno", "funcName",
    "created", "msecs", "relativeCreated", "thread", "threadName",
    "processName", "process", "message", "asctime",
}


class JsonFormatter(logging.Formatter):
    """Structured JSON log formatter."""

    def __init__(self, *, default_fields: Dict[str, Any] | None = None) -> None:
        super().__init__()
        self.default_fields = default_fields or {}

    def format(self, record: logging.LogRecord) -> str:
        payload: Dict[str, Any] = {
            "timestamp": datetime.fromtimestamp(record.created, tz=timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        payload.update(self.default_fields)
        payload.update(self._extract_extra(record))

        if record.exc_info:
            payload["exc_info"] = self.formatException(record.exc_info)
        if record.stack_info:
            payload["stack_info"] = record.stack_info

        return json.dumps(payload, default=str)

    def _extract_extra(self, record: logging.LogRecord) -> Dict[str, Any]:
        extras: Dict[str, Any] = {}
        for key, value in record.__dict__.items():
            if key in _STANDARD_ATTRS or key.startswith("_"):
                continue
            extras[key] = value
        return extras


class ColorConsoleFormatter(logging.Formatter):
    """Human-friendly console formatter with ANSI colours."""

    COLORS = {
        "DEBUG": "\033[36m",
        "INFO": "\033[32m",
        "WARNING": "\033[33m",
        "ERROR": "\033[31m",
        "CRITICAL": "\033[35m",
    }
    RESET = "\033[0m"
    DEFAULT_FMT = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    DEFAULT_DATE_FMT = "%Y-%m-%d %H:%M:%S"

    def __init__(self, fmt: str | None = None, datefmt: str | None = None) -> None:
        super().__init__(fmt or self.DEFAULT_FMT, datefmt or self.DEFAULT_DATE_FMT)

    def format(self, record: logging.LogRecord) -> str:
        base = super().format(record)
        color = self.COLORS.get(record.levelname, self.RESET)
        return f"{color}{base}{self.RESET}"


def setup_logging(force: bool = False) -> None:
    """Configure application-wide JSON logging."""
    global _LOGGING_CONFIGURED

    if _LOGGING_CONFIGURED and not force:
        return

    log_directory = Path(settings.LOG_DIRECTORY).expanduser().resolve()
    log_directory.mkdir(parents=True, exist_ok=True)
    app_log_path = log_directory / settings.LOG_FILE_NAME

    logging_config = {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "json": {
                "()": "app.core.logging_config.JsonFormatter",
                "default_fields": {"log_type": "application"},
            },
            "color": {
                "()": "app.core.logging_config.ColorConsoleFormatter",
            },
        },
        "handlers": {
            "default": {
                "class": "logging.StreamHandler",
                "formatter": "color",
                "level": settings.LOG_LEVEL,
                "stream": "ext://sys.stdout",
            },
            "file": {
                "class": "logging.handlers.TimedRotatingFileHandler",
                "formatter": "json",
                "level": settings.LOG_LEVEL,
                "filename": str(app_log_path),
                "when": "midnight",
                "interval": 1,
                "backupCount": 30,
                "utc": True,
                "encoding": "utf-8",
            },
        },
        "loggers": {
            "": {"handlers": ["default", "file"], "level": settings.LOG_LEVEL},
            "uvicorn": {
                "handlers": ["default", "file"],
                "level": settings.LOG_LEVEL,
                "propagate": False,
            },
            "uvicorn.error": {
                "handlers": ["default", "file"],
                "level": settings.LOG_LEVEL,
                "propagate": False,
            },
            "uvicorn.access": {
                "handlers": ["default", "file"],
                "level": settings.LOG_LEVEL,
                "propagate": False,
            },
        },
    }

    logging.config.dictConfig(logging_config)
    _LOGGING_CONFIGURED = True
