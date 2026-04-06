"""
Схемы для аутентификации.
"""
from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    """Запрос на регистрацию."""
    email: EmailStr
    password: str = Field(..., min_length=8)


class TokenResponse(BaseModel):
    """Ответ с JWT."""
    access_token: str
    token_type: str = "bearer"
