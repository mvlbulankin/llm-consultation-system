"""
Интеграционный тест OpenRouter клиента с respx.
"""

import respx
from app.services.openrouter_client import call_openrouter


@respx.mock
def test_call_openrouter_success():
    """Успешный запрос к OpenRouter возвращает текст ответа."""
    mock_json = {"choices": [{"message": {"content": "Это тестовый ответ от LLM."}}]}

    mock_route =respx.post("https://openrouter.ai/api/v1/chat/completions").respond(
        status_code=200, json=mock_json
    )

    result = call_openrouter("Привет, как дела?")

    assert "Это тестовый ответ от LLM" in result
    assert mock_route.called is True
