import pytest

@pytest.mark.asyncio
async def test_get_me(auth_client):
    resp = await auth_client.get("/users/me")
    assert resp.status_code == 200
    assert resp.json()["mobile"] == "9999999999"

@pytest.mark.asyncio
async def test_list_users(auth_client):
    resp = await auth_client.get("/users/")
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)

@pytest.mark.asyncio
async def test_unauthorized(client):
    resp = await client.get("/users/me")
    assert resp.status_code == 403