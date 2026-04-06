"""
Доменные HTTP-исключения Auth Service.
"""
from fastapi import HTTPException
from fastapi.responses import JSONResponse


class BaseHTTPException(HTTPException):
    """Базовое исключение."""

    def to_response(self):
        return JSONResponse(
            status_code=self.status_code,
            content={"detail": self.detail},
        )


class UserAlreadyExistsError(BaseHTTPException):
    def __init__(self):
        super().__init__(status_code=409, detail="Пользователь с таким email уже существует")


class InvalidCredentialsError(BaseHTTPException):
    def __init__(self):
        super().__init__(status_code=401, detail="Неверный email или пароль")


class InvalidTokenError(BaseHTTPException):
    def __init__(self):
        super().__init__(status_code=401, detail="Неверный токен")


class TokenExpiredError(BaseHTTPException):
    def __init__(self):
        super().__init__(status_code=401, detail="Токен истёк")


class UserNotFoundError(BaseHTTPException):
    def __init__(self):
        super().__init__(status_code=404, detail="Пользователь не найден")


class PermissionDeniedError(BaseHTTPException):
    def __init__(self):
        super().__init__(status_code=403, detail="Доступ запрещён")
