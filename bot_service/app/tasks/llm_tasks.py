import asyncio
from celery import shared_task
from aiogram import Bot
from app.services.openrouter_client import call_openrouter
from app.core.config import settings

MAX_TG_LENGTH = 4000 

async def send_to_telegram(tg_chat_id: int, text: str):
    """
    Асинхронная обертка для безопасной отправки сообщений.
    Разбивает длинный текст на части.
    """
    async with Bot(token=settings.TELEGRAM_BOT_TOKEN) as bot:
        for i in range(0, len(text), MAX_TG_LENGTH):
            chunk = text[i:i + MAX_TG_LENGTH]
            await bot.send_message(chat_id=tg_chat_id, text=chunk)

@shared_task
def llm_request(tg_chat_id: int, prompt: str):
    """
    Celery-задача для асинхронной обработки запроса к LLM.
    1. Вызывает OpenRouter
    2. Отправляет ответ пользователю в Telegram
    Запускается из handlers.py через .delay()
    Не блокирует Telegram-бота.
    """
    try:
        # Синхронный вызов к LLM
        response_text = call_openrouter(prompt)
        
        # Единый event loop для отправки всех чанков
        asyncio.run(send_to_telegram(tg_chat_id, response_text))
        
    except Exception as e:
        error_msg = f"Ошибка при обработке запроса: {str(e)}"
        asyncio.run(send_to_telegram(tg_chat_id, error_msg))
