
import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from main import app

@pytest_asyncio.fixture
async def client():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c

@pytest_asyncio.fixture
async def auth_client(client):
    await client.post("/auth/register", json={
        "mobile": "9999999999", "name": "Test User", "password": "test123"
    })
    resp = await client.post("/auth/login", json={
        "mobile": "9999999999", "password": "test123"
    })
    token = resp.json()["access_token"]
    client.headers["Authorization"] = f"Bearer {token}"
    return client