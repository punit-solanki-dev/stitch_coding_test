#!/bin/sh
set -eu

APP_ENV="${ENV:-local}"
export ENV="$APP_ENV"

echo "Starting background worker (env=$APP_ENV)..."
uv run python -m app.jobs.worker
