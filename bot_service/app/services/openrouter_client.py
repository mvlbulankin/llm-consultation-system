import httpx
from app.core.config import settings


def call_openrouter(prompt: str) -> str:
    """
    Синхронный клиент OpenRouter (вызывается из Celery-задачи).
    Формирует payload, добавляет обязательные заголовки.
    Возвращает текст ответа или сообщение об ошибке.
    """
    url = f"{settings.OPENROUTER_BASE_URL}/chat/completions"

    headers = {
        "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
        "HTTP-Referer": settings.OPENROUTER_SITE_URL,
        "X-Title": settings.OPENROUTER_APP_NAME,
        "Content-Type": "application/json",
    }

    payload = {
        "model": settings.OPENROUTER_MODEL,
        "messages": [{"role": "user", "content": prompt}],
    }

    try:
        with httpx.Client(timeout=60.0) as client:
            response = client.post(url, json=payload, headers=headers)
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"].strip()
    except httpx.HTTPStatusError as e:
        return f"Ошибка OpenRouter ({e.response.status_code}): {e.response.text[:200]}"
    except Exception as e:
        return f"Ошибка соединения с OpenRouter: {str(e)}"
