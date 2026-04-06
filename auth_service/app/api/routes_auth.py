"""
Эндпоинты Auth Service.
"""
from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm

from app.schemas.auth import RegisterRequest, TokenResponse
from app.schemas.user import UserPublic
from app.usecases.auth import AuthUseCase
from app.api.deps import get_auth_usecase, get_current_user_id
from app.core.exceptions import (
    UserAlreadyExistsError,
    InvalidCredentialsError,
    UserNotFoundError,
)


router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserPublic)
async def register(
    data: RegisterRequest,
    usecase: AuthUseCase = Depends(get_auth_usecase),
):
    try:
        user = await usecase.register(data.email, data.password)
        return user
    except UserAlreadyExistsError as e:
        raise e


@router.post("/login", response_model=TokenResponse)
async def login(
    form: OAuth2PasswordRequestForm = Depends(),
    usecase: AuthUseCase = Depends(get_auth_usecase),
):
    try:
        token = await usecase.login(form.username, form.password)
        return TokenResponse(access_token=token)
    except InvalidCredentialsError as e:
        raise e


@router.get("/me", response_model=UserPublic)
async def me(
    user_id: int = Depends(get_current_user_id),
    usecase: AuthUseCase = Depends(get_auth_usecase),
):
    try:
        return await usecase.get_profile(user_id)
    except UserNotFoundError as e:
        raise e
