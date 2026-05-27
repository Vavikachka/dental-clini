import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app
import asyncio


@pytest.mark.asyncio
async def test_register_user():
    """Тест регистрации пользователя"""
    await asyncio.sleep(0.1)  # Ждём создания таблиц
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post("/register", json={
            "email": "newuser@example.com",
            "password": "password123"
        })
        assert response.status_code == 200
        assert "access_token" in response.json()


@pytest.mark.asyncio
async def test_login_user():
    """Тест логина пользователя"""
    await asyncio.sleep(0.1)
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Создаём пользователя
        await client.post("/register", json={
            "email": "logintest@example.com",
            "password": "testpass123"
        })

        # Логинимся
        response = await client.post("/token", data={
            "username": "logintest@example.com",
            "password": "testpass123"
        })
        assert response.status_code == 200
        assert "access_token" in response.json()


@pytest.mark.asyncio
async def test_get_profile_unauthorized():
    """Тест доступа к профилю без токена (должен быть 401)"""
    await asyncio.sleep(0.1)
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/profile")
        assert response.status_code == 401


@pytest.mark.asyncio
async def test_protected_route_with_token():
    """Тест доступа к профилю с токеном"""
    await asyncio.sleep(0.1)
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Регистрируем пользователя
        reg_resp = await client.post("/register", json={
            "email": "protected@example.com",
            "password": "secret123"
        })
        token = reg_resp.json()["access_token"]

        # Доступ к защищённому маршруту
        response = await client.get("/profile", headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 200
        assert response.json()["email"] == "protected@example.com"