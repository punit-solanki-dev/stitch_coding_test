FROM python:3.12-slim AS base

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    UV_PROJECT_ENVIRONMENT=".venv"

RUN apt-get update \
    && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/*

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app


FROM base AS builder

COPY pyproject.toml ./
RUN uv sync --no-dev --no-cache 2>/dev/null || true

COPY . .
RUN uv sync --no-dev --no-cache \
    && rm -rf /root/.cache


FROM base AS runtime

ARG ENV=local
ENV ENV=$ENV

WORKDIR /app
COPY --from=builder /app /app
EXPOSE 8080

CMD ["sh", "./run.sh"]
