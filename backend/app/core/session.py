import importlib
import pkgutil
import time

from sqlalchemy.exc import OperationalError
from sqlmodel import Session, SQLModel, create_engine, text

from app.core.db import get_connect_args, get_db_url


engine = create_engine(
    get_db_url(),
    echo=False,
    connect_args=get_connect_args(),
)


def import_all_models():
    """Dynamically import all model modules so SQLModel registers them."""
    models_pkg = importlib.import_module("app.models")
    for _, module_name, _ in pkgutil.walk_packages(models_pkg.__path__):
        full_module_name = f"{models_pkg.__name__}.{module_name}"
        importlib.import_module(full_module_name)


def init_db(retries: int = 5, delay: int = 3):
    """Ensure the database is reachable; schema changes are handled by Alembic."""
    import_all_models()
    for attempt in range(1, retries + 1):
        try:
            with engine.connect() as connection:
                connection.execute(text("SELECT 1"))
            return
        except OperationalError as db_err:
            if attempt == retries:
                raise RuntimeError(
                    f"Database initialization failed after {retries} attempts: {db_err}"
                ) from db_err
            time.sleep(delay)
        except Exception as db_err:
            raise RuntimeError(
                f"Unexpected error while checking database connectivity: {db_err}"
            ) from db_err


def get_session():
    """Yield a new SQLModel session (FastAPI dependency)."""
    with Session(engine) as session:
        yield session
