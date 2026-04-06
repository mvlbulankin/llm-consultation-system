"""
Точка входа FastAPI для Auth Service.
Сборка приложения, подключение роутеров и обработка исключений.
"""
from fastapi import FastAPI
from contextlib import asynccontextmanager

from app.core.config import settings
from app.core.exceptions import BaseHTTPException
from app.api.router import router as api_router
from app.db.base import Base
from app.db.session import engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Создаём таблицы при старте."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield


app = FastAPI(
    title=settings.APP_NAME,
    description="Сервис аутентификации и выдачи JWT",
    lifespan=lifespan,
)


@app.exception_handler(BaseHTTPException)
async def base_http_exception_handler(request, exc: BaseHTTPException):
    return exc.to_response()


app.include_router(api_router)


@app.get("/health")
def health():
    """Простой health-check."""
    return {"status": "ok", "service": settings.APP_NAME}
