"""
Создание объекта Celery и регистрация задач.
"""
from celery import Celery

from app.core.config import settings


app = Celery(
    "bot_service",
    broker=settings.RABBITMQ_URL,
    backend=settings.REDIS_URL,
    include=["app.tasks.llm_tasks"],
)

app.autodiscover_tasks(["app.tasks"])
