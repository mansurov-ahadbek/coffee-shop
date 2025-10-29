import redis.asyncio as redis
from app.core.config import settings

redis_client = None

async def init_redis():
    global redis_client
    redis_client = await redis.from_url(
        f"redis://coffee-redis:6379/0",
        decode_responses=True
    )
    return redis_client


async def close_redis():
    global redis_client
    await redis_client.close()