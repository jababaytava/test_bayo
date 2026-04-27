import redis.asyncio as redis
import os
import logging

logger = logging.getLogger(__name__)

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

redis_client = redis.from_url(REDIS_URL, decode_responses=True)


async def push_lead_to_queue(lead_data: str):
    try:
        await redis_client.lpush("leads_queue", lead_data)
    except Exception as e:
        logger.error(f"Failed to push lead to Redis: {e}")
        raise e
