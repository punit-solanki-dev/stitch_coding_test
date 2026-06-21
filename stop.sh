#!/bin/bash
set -e

echo "Stopping all services..."
docker compose \
    -f docker-compose.yml \
    -f docker-compose.db.yml \
    -f docker-compose.queue.yml \
    down

echo "All services stopped."
