import pytest

@pytest.mark.asyncio
async def test_register(client):
    resp = await client.post("/auth/register", json={
        "mobile": "8888888888", "name": "User1", "password": "pass123"
    })
    assert resp.status_code == 200
    assert "access_token" in resp.json()

@pytest.mark.asyncio
async def test_duplicate_register(client):
    data = {"mobile": "7777777777", "name": "User2", "password": "pass123"}
    await client.post("/auth/register", json=data)
    resp = await client.post("/auth/register", json=data)
    assert resp.status_code == 400

@pytest.mark.asyncio
async def test_login_success(client):
    await client.post("/auth/register", json={
        "mobile": "6666666666", "name": "User3", "password": "abc123"
    })
    resp = await client.post("/auth/login", json={
        "mobile": "6666666666", "password": "abc123"
    })
    assert resp.status_code == 200

@pytest.mark.asyncio
async def test_login_wrong_password(client):
    resp = await client.post("/auth/login", json={
        "mobile": "6666666666", "password": "wrong"
    })
    assert resp.status_code == 401