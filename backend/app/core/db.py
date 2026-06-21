from typing import Optional

from sqlalchemy.engine import URL

from app.core.configs import settings


def get_db_url() -> str:
    """Construct the database URL from individual settings components."""
    url = URL.create(
        drivername=settings.DB_PREFIX,
        username=settings.DB_USERNAME,
        password=settings.DB_PASSWORD,
        host=settings.DB_HOST,
        port=settings.DB_PORT,
        database=settings.DB_NAME,
    )
    return str(url.render_as_string(hide_password=False))


def get_connect_args() -> dict:
    """Return connection arguments for the database engine."""
    return {"options": "-c timezone=UTC"}
