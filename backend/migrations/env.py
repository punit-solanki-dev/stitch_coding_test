import importlib
import pkgutil
from logging.config import fileConfig

from alembic import context
from sqlmodel import SQLModel

from app.core.db import get_db_url

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Dynamically import all models so metadata is populated
models_pkg = importlib.import_module("app.models")
for _, module_name, _ in pkgutil.walk_packages(models_pkg.__path__):
    importlib.import_module(f"{models_pkg.__name__}.{module_name}")

target_metadata = SQLModel.metadata


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode."""
    url = get_db_url()
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode."""
    from sqlalchemy import create_engine

    connectable = create_engine(get_db_url())

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
