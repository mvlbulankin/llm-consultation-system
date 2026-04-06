"""
Модульные тесты (unit tests) для core/security.py
Проверяем хеширование паролей и работу JWT.
"""

from datetime import datetime, timezone
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_token,
)


def test_hash_password():
    """Хеш пароля никогда не равен исходному паролю."""
    password = "my_strong_password_123"
    hashed = hash_password(password)
    assert hashed != password
    assert hashed.startswith("$2b$")


def test_verify_password_success():
    """Правильный пароль проходит верификацию."""
    password = "secret123"
    hashed = hash_password(password)
    assert verify_password(password, hashed) is True


def test_verify_password_fail():
    """Неправильный пароль НЕ проходит верификацию."""
    password = "secret123"
    hashed = hash_password(password)
    assert verify_password("wrong_password", hashed) is False


def test_create_and_decode_access_token():
    """
    Создаём JWT через create_access_token и декодируем его.
    Проверяем обязательные поля: sub, role, iat, exp.
    Проверяем, что токен ещё действителен.
    """
    user_id = 42
    role = "user"

    token = create_access_token({"sub": str(user_id), "role": role})

    payload = decode_token(token)

    assert payload["sub"] == str(user_id)
    assert payload["role"] == role
    assert "iat" in payload
    assert "exp" in payload

    exp_time = datetime.fromtimestamp(payload["exp"], tz=timezone.utc)
    assert exp_time > datetime.now(timezone.utc)
