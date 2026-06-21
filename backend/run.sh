#!/bin/sh
set -eu

APP_ENV="${ENV:-local}"
export ENV="$APP_ENV"

echo "Running Alembic migrations for '$APP_ENV'..."
uv run alembic upgrade head

echo "Seeding database..."
uv run python seed.py

PORT="${PORT:-8080}"
echo "Starting API server on port $PORT (env=$APP_ENV)..."
uv run uvicorn app.main:app --host 0.0.0.0 --port "$PORT" --reload
