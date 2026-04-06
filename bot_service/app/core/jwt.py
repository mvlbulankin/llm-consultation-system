"""
Проверка JWT в Bot Service.
"""
from jose import jwt, JWTError

from app.core.config import settings


def decode_and_validate(token: str) -> dict:
    """Декодирует токен и проверяет подпись и срок действия."""
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET,
            algorithms=[settings.JWT_ALG],
        )
        if "sub" not in payload:
            raise ValueError("Токен не содержит user_id")
        return payload
    except JWTError as e:
        raise ValueError(f"Неверный токен: {e}")
