import pytest

@pytest.mark.asyncio
async def test_get_empty_chat_history(auth_client):
    resp = await auth_client.get("/messages/some-other-user-id")
    assert resp.status_code == 200
    assert resp.json() == []