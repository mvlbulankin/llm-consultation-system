import pytest
from unittest.mock import AsyncMock
from fakeredis import FakeRedis

@pytest.fixture
def mock_redis():
    """
    Создаем AsyncMock, который имитирует асинхронный клиент Redis.
    Методы get/set будут работать через FakeRedis для хранения данных.
    """
    fake = FakeRedis(decode_responses=True)
    ar = AsyncMock()
    
    # Имитируем асинхронное поведение для основных методов
    async def _get(key): return fake.get(key)
    async def _set(key, val, ex=None): return fake.set(key, val, ex=ex)
    async def _delete(key): return fake.delete(key)
    
    ar.get.side_effect = _get
    ar.set.side_effect = _set
    ar.delete.side_effect = _delete
    return ar

@pytest.fixture(autouse=True)
def patch_redis(monkeypatch, mock_redis):
    """Патчим функцию get_redis в модуле хендлеров."""
    # Важно: патчим там, где функция ИМПОРТИРОВАНА
    monkeypatch.setattr("app.bot.handlers.get_redis", lambda: mock_redis)
