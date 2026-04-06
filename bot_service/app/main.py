"""
FastAPI-приложение Bot Service.
Запускается отдельно через dispatcher.
"""
from fastapi import FastAPI

from app.core.config import settings


app = FastAPI(title=settings.APP_NAME)


@app.get("/health")
def health():
    """Health-check Bot Service."""
    return {"status": "ok", "service": settings.APP_NAME}
