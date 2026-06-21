"""Background worker that processes jobs from the Redis queue.

Usage:
    uv run python -m app.jobs.worker
"""

import logging
import signal
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app.core.logging_config import setup_logging
from app.core.redis_client import RedisClient
from app.core.session import init_db
from app.jobs.tasks import TASK_HANDLERS

setup_logging()
logger = logging.getLogger("worker")

_shutdown = False


def _signal_handler(signum, frame):
    global _shutdown
    logger.info("Shutdown signal received, finishing current job...")
    _shutdown = True


def run_worker():
    """Main worker loop: dequeue jobs and dispatch to handlers."""
    global _shutdown

    signal.signal(signal.SIGINT, _signal_handler)
    signal.signal(signal.SIGTERM, _signal_handler)

    logger.info("Initializing database connection...")
    init_db()

    redis_client = RedisClient()
    logger.info("Worker started. Waiting for jobs...")

    while not _shutdown:
        try:
            job = redis_client.dequeue()
            if job is None:
                import time
                time.sleep(1)
                continue

            job_type = job.get("type")
            payload = job.get("payload", {})

            handler = TASK_HANDLERS.get(job_type)
            if handler:
                logger.info(f"Processing job: {job_type}")
                try:
                    handler(payload)
                    logger.info(f"Job completed: {job_type}")
                except Exception as e:
                    logger.error(f"Job failed: {job_type} - {e}", exc_info=True)
            else:
                logger.warning(f"Unknown job type: {job_type}")

        except Exception as e:
            logger.error(f"Worker error: {e}", exc_info=True)

    redis_client.close()
    logger.info("Worker shut down gracefully.")


if __name__ == "__main__":
    run_worker()
