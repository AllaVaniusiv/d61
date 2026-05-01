"""
Redis configuration for IoT SaaS Platform

Redis connection setup for caching,
session storage, and background tasks.
"""

import redis.asyncio as redis
from typing import Optional

from app.config.settings import get_settings

# Redis connection
settings = get_settings()
redis_client: Optional[redis.Redis] = None


async def get_redis() -> redis.Redis:
    """
    Get Redis client connection.
    
    Returns:
        redis.Redis: Redis client instance
    """
    global redis_client
    
    if redis_client is None:
        redis_client = redis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True
        )
    
    return redis_client


async def init_redis() -> None:
    """
    Initialize Redis connection.
    """
    await get_redis()


async def close_redis() -> None:
    """
    Close Redis connection.
    """
    global redis_client
    if redis_client:
        await redis_client.close()
