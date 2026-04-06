from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command
from app.core.jwt import decode_and_validate
from app.infra.redis import get_redis
from app.tasks.llm_tasks import llm_request

router = Router()


@router.message(Command("start"))
async def handle_start(message: Message):
    """
    Команда /start - приветствие и инструкция.
    """
    await message.answer(
        "👋 Привет! Это бот с доступом к большой языковой модели по JWT-токену.\n\n"
        "Как пользоваться:\n"
        "1. Зарегистрируйся и получи токен в Auth Service\n"
        "2. Отправь мне: <b>/token &lt;JWT&gt;</b>\n"
        "3. Пиши любой вопрос - и я отвечу\n\n"
        "Команды:\n"
        "/start - это сообщение\n"
        "/token &lt;JWT&gt; - сохранить токен\n"
        "/help - показать помощь"
    )


@router.message(Command("help"))
async def handle_help(message: Message):
    """Простая помощь."""
    await message.answer(
        "📌 Доступные команды:\n"
        "/start - приветствие\n"
        "/token &lt;JWT&gt; - сохранить токен авторизации\n"
        "Любой текст - запрос к LLM (только после сохранения токена)"
    )


@router.message(Command("token"))
async def handle_token(message: Message):
    """
    /token <JWT>
    Сохраняет валидный токен в Redis.
    """
    args = message.text.split(maxsplit=1)
    if len(args) < 2:
        await message.answer("Использование: /token &lt;JWT-токен&gt;")
        return

    token = args[1].strip()

    try:
        decode_and_validate(token)
        user_id = message.from_user.id
        redis = get_redis()
        await redis.set(f"token:{user_id}", token, ex=3600)
        await message.answer("✅ Токен успешно сохранён!\nТеперь отправляйте вопросы.")
    except ValueError as e:
        await message.answer(f"❌ {str(e)}\nПройдите авторизацию в Auth Service.")


@router.message(F.text)
async def handle_text(message: Message):
    """
    Любое текстовое сообщение.
    Публикует задачу в Celery.
    """
    user_id = message.from_user.id
    redis = get_redis()
    token = await redis.get(f"token:{user_id}")

    if not token:
        await message.answer(
            "🔑 Токен не найден.\n\n"
            "1. Зарегистрируйся/войди в Auth Service\n"
            "2. Скопируй JWT\n"
            "3. Отправь боту: <b>/token &lt;JWT&gt;</b>"
        )
        return

    try:
        decode_and_validate(token)

        # Отправляем задачу в очередь RabbitMQ
        llm_request.delay(message.chat.id, message.text)

        # Задача с задержкой 10 секунд, чтобы было видно очередь в RabbitMQ UI
        # llm_request.apply_async(
        #     args=(message.chat.id, message.text),
        #     countdown=10,
        # )
        
        await message.answer(
            "✅ Запрос принят в обработку...."
        )
    except ValueError as e:
        await message.answer(f"❌ {str(e)}\nОбновите токен командой /token")
        await redis.delete(f"token:{user_id}")
        