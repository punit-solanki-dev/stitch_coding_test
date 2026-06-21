from sqlmodel import Session

from app.core.session import get_session


def get_db_session():
    """FastAPI dependency for database session injection."""
    yield from get_session()
