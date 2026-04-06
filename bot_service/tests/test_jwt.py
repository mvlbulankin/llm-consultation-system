"""
Модульные тесты для core/jwt.py
Проверяем decode_and_validate.
"""

import pytest
from jose import jwt
from datetime import datetime, timedelta, timezone
from app.core.jwt import decode_and_validate
from app.core.config import settings


def test_decode_valid_token():
    """Валидный токен успешно декодируется."""
    payload = {"sub": "123", "role": "user"}
    token = jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALG)

    decoded = decode_and_validate(token)
    assert decoded["sub"] == "123"
    assert decoded["role"] == "user"


def test_decode_invalid_token_raises():
    """Случайные символы вместо токена → ValueError."""
    with pytest.raises(ValueError):
        decode_and_validate("this.is.not.a.valid.token")


def test_decode_expired_token_raises():
    """Истёкший токен → ValueError."""
    expired = {
        "sub": "123",
        "role": "user",
        "exp": datetime.now(timezone.utc) - timedelta(minutes=10),
    }
    token = jwt.encode(expired, settings.JWT_SECRET, algorithm=settings.JWT_ALG)

    with pytest.raises(ValueError) as exc:
        decode_and_validate(token)
    assert "expired" in str(exc.value).lower()
