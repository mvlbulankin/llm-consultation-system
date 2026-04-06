import redis.asyncio as aioredis
from app.core.config import settings


def get_redis() -> aioredis.Redis:
    """
    Единая точка получения асинхронного клиента Redis.
    Используется в handlers.py для хранения/чтения JWT-токена пользователя.
    """
    return aioredis.from_url(
        settings.REDIS_URL,
        decode_responses=True,
    )
