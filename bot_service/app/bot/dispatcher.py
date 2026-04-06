import asyncio
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from app.bot.handlers import router
from app.core.config import settings


def create_bot() -> Bot:
    """Создаёт экземпляр Telegram-бота с настройками."""
    return Bot(
        token=settings.TELEGRAM_BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )


def create_dispatcher() -> Dispatcher:
    """Создаёт Dispatcher и подключает все роутеры/хэндлеры."""
    dp = Dispatcher()
    dp.include_router(router)
    return dp


async def main():
    """Точка входа для запуска бота."""
    bot = create_bot()
    dp = create_dispatcher()
    print(f"[{settings.APP_NAME}] Бот запущен...")
    await dp.start_polling(bot, skip_updates=True)


if __name__ == "__main__":
    asyncio.run(main())
