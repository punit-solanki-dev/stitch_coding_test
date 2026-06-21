import asyncio
import json
import logging
from typing import List
from fastapi import WebSocket
import redis.asyncio as aioredis
from app.core.configs import settings

logger = logging.getLogger(__name__)

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self._redis_client = None
        self._pubsub = None
        self._listener_task = None

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"WebSocket client connected. Total connections: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            logger.info(f"WebSocket client disconnected. Total connections: {len(self.active_connections)}")

    async def broadcast(self, message: dict):
        logger.info(f"Broadcasting websocket message: {message}")
        # Make a copy of connections to avoid modification issues during iteration
        for connection in list(self.active_connections):
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.warning(f"Error broadcasting to client, removing connection: {e}")
                self.disconnect(connection)

    async def start_redis_listener(self):
        """Start the background task to listen to Redis Pub/Sub updates."""
        if self._listener_task is not None:
            return

        logger.info("Starting Redis Pub/Sub listener background task...")
        self._listener_task = asyncio.create_task(self._redis_listener_loop())

    async def _redis_listener_loop(self):
        while True:
            try:
                self._redis_client = aioredis.from_url(
                    str(settings.REDIS_URL),
                    decode_responses=True,
                    socket_timeout=None,
                    socket_connect_timeout=None
                )
                self._pubsub = self._redis_client.pubsub()
                await self._pubsub.subscribe("ticket_updates")
                logger.info("Subscribed to Redis channel 'ticket_updates'")

                while True:
                    try:
                        # Wait for message with a timeout to keep the loop active and check for cancellations
                        message = await self._pubsub.get_message(ignore_subscribe_messages=True, timeout=1.0)
                        if message and message.get("type") == "message":
                            try:
                                data = json.loads(message["data"])
                                await self.broadcast(data)
                            except Exception as parse_err:
                                logger.error(f"Error parsing pubsub message data: {parse_err}")
                    except (asyncio.TimeoutError, TimeoutError):
                        # Expected when no messages arrive within timeout
                        pass
                    except Exception as loop_err:
                        logger.warning(f"Error in pubsub read loop: {loop_err}")
                        raise loop_err
                    await asyncio.sleep(0.1)
            except asyncio.CancelledError:
                logger.info("Redis listener task cancelled.")
                break
            except Exception as e:
                logger.error(f"Redis listener connection failed: {e}. Retrying in 5 seconds...")
                await asyncio.sleep(5)
            finally:
                if self._pubsub:
                    try:
                        await self._pubsub.unsubscribe("ticket_updates")
                        await self._pubsub.close()
                    except Exception:
                        pass
                if self._redis_client:
                    try:
                        await self._redis_client.close()
                    except Exception:
                        pass


ws_manager = ConnectionManager()
