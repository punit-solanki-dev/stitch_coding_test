import json
import logging
from typing import Optional

import redis

from app.core.configs import settings

logger = logging.getLogger(__name__)

QUEUE_NAME = "ticket_processing_queue"


class RedisClient:
    """Synchronous Redis client for queue operations."""

    _instance: Optional["RedisClient"] = None
    _client: Optional[redis.Redis] = None

    def __new__(cls) -> "RedisClient":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def get_client(self) -> redis.Redis:
        """Returns a Redis client instance, creating one if needed."""
        if self._client is None:
            self._client = redis.from_url(
                str(settings.REDIS_URL),
                decode_responses=True,
            )
        return self._client

    def enqueue(self, job_type: str, payload: dict) -> None:
        """Push a job onto the processing queue."""
        client = self.get_client()
        job_data = json.dumps({"type": job_type, "payload": payload})
        client.rpush(QUEUE_NAME, job_data)
        logger.info(f"Enqueued job: {job_type} for ticket {payload.get('ticket_id')}")

    def publish(self, channel: str, message: dict) -> None:
        """Publish a message to a Redis channel."""
        client = self.get_client()
        client.publish(channel, json.dumps(message))
        logger.info(f"Published message to channel {channel}: {message}")

    def dequeue(self) -> Optional[dict]:
        """Pop a job from the processing queue (non-blocking)."""
        client = self.get_client()
        result = client.lpop(QUEUE_NAME)
        if result:
            return json.loads(result)
        return None

    def close(self) -> None:
        """Close the Redis connection."""
        if self._client:
            self._client.close()
            self._client = None
