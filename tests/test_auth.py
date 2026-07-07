import pytest


@pytest.mark.asyncio
async def test_signup(client):
    response = await client.post(
        "/auth/signup",
        json={"email": "new@test.com", "password": "password123"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "new@test.com"
    assert data["role"] == "user"


@pytest.mark.asyncio
async def test_signup_duplicate_email(client, test_user):
    response = await client.post(
        "/auth/signup",
        json={"email": "user@test.com", "password": "password123"},
    )
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_login(client, test_user):
    response = await client.post(
        "/auth/login",
        data={"username": "user@test.com", "password": "password123"},
    )
    assert response.status_code == 200
    assert "access_token" in response.json()


@pytest.mark.asyncio
async def test_login_wrong_password(client, test_user):
    response = await client.post(
        "/auth/login",
        data={"username": "user@test.com", "password": "wrong"},
    )
    assert response.status_code == 401
