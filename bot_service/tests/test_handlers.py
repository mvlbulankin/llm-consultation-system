import pytest
from unittest.mock import AsyncMock
from aiogram.types import User, Chat
from app.bot.handlers import handle_token, handle_text 

@pytest.mark.asyncio
async def test_handle_token_success(mock_redis, mocker):
    """/token - валидный токен сохраняется в Redis."""
    # Создаем мок сообщения
    fake_msg = AsyncMock() 
    fake_msg.text = "/token valid_jwt_here"
    fake_msg.from_user = User(id=777, is_bot=False, first_name="Test")
    
    # Явно указываем, что answer - это асинхронная корутина
    fake_msg.answer = AsyncMock()

    mocker.patch("app.bot.handlers.decode_and_validate", return_value={"sub": "123"})

    await handle_token(fake_msg)

    # Проверяем вызов
    mock_redis.set.assert_awaited_once()
    fake_msg.answer.assert_awaited()
    assert "успешно сохранён" in fake_msg.answer.call_args[0][0]


@pytest.mark.asyncio
async def test_handle_text_with_token(mock_redis, mocker):
    """Если есть токен, то задача уходит в Celery."""
    fake_msg = AsyncMock()
    fake_msg.text = "Как дела?"
    
    # Инициализируем объекты
    fake_msg.from_user = User(id=777, is_bot=False, first_name="Test")
    fake_msg.chat = Chat(id=999, type="private") 
    fake_msg.answer = AsyncMock()

    # Имитируем наличие токена в Redis
    await mock_redis.set("token:777", "valid.token")
    
    mocker.patch("app.bot.handlers.decode_and_validate")
    mock_delay = mocker.patch("app.tasks.llm_tasks.llm_request.delay")

    await handle_text(fake_msg)

    mock_delay.assert_called_once_with(999, "Как дела?")
    fake_msg.answer.assert_awaited()
