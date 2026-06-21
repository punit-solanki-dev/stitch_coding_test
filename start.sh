#!/bin/bash
set -e

echo "============================================"
echo "  Support Ticket System - Starting All Services"
echo "============================================"
echo ""

# Check Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "ERROR: Docker is not running. Please start Docker first."
    exit 1
fi

# Set environment
export ENV="${ENV:-local}"

# Load env file if it exists
ENV_FILE="backend/.env.${ENV}"
if [ -f "$ENV_FILE" ]; then
    echo "Loading environment from $ENV_FILE..."
    while IFS= read -r line || [ -n "$line" ]; do
        if [[ ! "$line" =~ ^# ]] && [[ "$line" =~ = ]]; then
            key=$(echo "$line" | cut -d'=' -f1 | tr -d ' "')
            val=$(echo "$line" | cut -d'=' -f2- | sed -e 's/^"//' -e 's/"$//' -e "s/^'//" -e "s/'$//")
            export "$key"="$val"
        fi
    done < "$ENV_FILE"
fi

export GEMINI_API_KEY="${GEMINI_API_KEY:-}"

echo "Environment: $ENV"
if [ -n "$GEMINI_API_KEY" ]; then
    echo "Gemini AI: Enabled"
else
    echo "Gemini AI: Disabled (using heuristic fallbacks)"
fi
echo ""

# Build and start all services
echo "Starting services (db, redis, api, worker)..."
docker compose \
    -f docker-compose.yml \
    -f docker-compose.db.yml \
    -f docker-compose.queue.yml \
    up --build -d

echo ""
echo "Waiting for services to be healthy..."
sleep 10

# Show status
docker compose \
    -f docker-compose.yml \
    -f docker-compose.db.yml \
    -f docker-compose.queue.yml \
    ps

echo ""
echo "============================================"
echo "  All services started!"
echo ""
echo "  API:     http://localhost:8080"
echo "  Swagger: http://localhost:8080/api/v1/docs"
echo "  ReDoc:   http://localhost:8080/api/v1/redoc"
echo ""
echo "  To view logs:  docker compose -f docker-compose.yml -f docker-compose.db.yml -f docker-compose.queue.yml logs -f"
echo "  To stop:       ./stop.sh"
echo "============================================"
