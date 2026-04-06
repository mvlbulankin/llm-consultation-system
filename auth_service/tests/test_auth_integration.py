"""
Интеграционные тесты Auth Service.
Полный пользовательский сценарий + негативные кейсы.
"""

import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

from app.main import app
from app.api.deps import get_db
from app.db.base import Base


TEST_DB_URL = "sqlite+aiosqlite:///:memory:"

test_engine = create_async_engine(TEST_DB_URL, echo=False)
TestingSessionLocal = async_sessionmaker(bind=test_engine, expire_on_commit=False)


@pytest.fixture(autouse=True)
async def setup_database():
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


async def override_get_db():
    async with TestingSessionLocal() as session:
        yield session


@pytest.fixture
async def test_client():
    app.dependency_overrides[get_db] = override_get_db
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        yield client
    app.dependency_overrides.clear()


def _debug_response(resp, expected_status: int, test_name: str = ""):
    """Выводит подробный дебаг при любой ошибке."""
    if resp.status_code != expected_status:
        print("\n" + "="*70)
        print(f"ОШИБКА в {test_name}: ожидали {expected_status}, получили {resp.status_code}")
        print("URL:", resp.request.url)
        try:
            print("Body:", resp.json())
        except Exception:
            print("Body (text):", resp.text)
        print("="*70 + "\n")


# ====================== ТЕСТЫ ======================

async def test_full_auth_flow(test_client):
    """Полный happy-path: register → login → /me"""
    reg_data = {"email": "testuser@email.com", "password": "strongpass123"}   # ≥8 символов

    reg_resp = await test_client.post("/auth/register", json=reg_data)
    _debug_response(reg_resp, 200, "test_full_auth_flow")
    assert reg_resp.status_code == 200

    login_form = {"username": "testuser@email.com", "password": "strongpass123"}
    login_resp = await test_client.post("/auth/login", data=login_form)
    assert login_resp.status_code == 200
    token = login_resp.json()["access_token"]

    me_resp = await test_client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_resp.status_code == 200


async def test_register_duplicate_email(test_client):
    """Повторная регистрация → 409 (UserAlreadyExistsError)"""
    data = {"email": "duplicate@email.com", "password": "strongpass123"}   # ≥8 символов

    # Первый запрос — должен пройти
    first_resp = await test_client.post("/auth/register", json=data)
    _debug_response(first_resp, 200, "test_register_duplicate_email (first)")
    assert first_resp.status_code == 200

    # Второй запрос — должен вернуть 409
    second_resp = await test_client.post("/auth/register", json=data)
    _debug_response(second_resp, 409, "test_register_duplicate_email (second)")
    assert second_resp.status_code == 409


async def test_login_wrong_password(test_client):
    """Логин с неверным паролем → 401"""
    await test_client.post(
        "/auth/register",
        json={"email": "wrong@email.com", "password": "strongpass123"}
    )
    resp = await test_client.post(
        "/auth/login",
        data={"username": "wrong@email.com", "password": "wrongpassword"}   # любой неверный
    )
    assert resp.status_code == 401


async def test_me_without_token(test_client):
    """/me без токена → 401"""
    resp = await test_client.get("/auth/me")
    assert resp.status_code == 401


async def test_me_invalid_token(test_client):
    """/me с неверным токеном → 401"""
    resp = await test_client.get(
        "/auth/me", headers={"Authorization": "Bearer invalid.token.here"}
    )
    assert resp.status_code == 401
