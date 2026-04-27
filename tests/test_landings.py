import pytest
from httpx import ASGITransport, AsyncClient
from app.landings_service.main import app
from app.shared.db import get_db
from unittest.mock import patch, AsyncMock


@pytest.mark.asyncio
async def test_create_lead_success(test_db, auth_token):
    async def override_get_db():
        async with test_db() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db

    lead_data = {
        "name": "Ivan",
        "phone": "+380501234567",
        "country": "UA",
        "offer_id": 1,
        "affiliate_id": 1,
    }

    with patch(
        "app.landings_service.main.push_lead_to_queue", new_callable=AsyncMock
    ) as mock_push:
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as ac:
            response = await ac.post(
                "/lead",
                json=lead_data,
                headers={"Authorization": f"Bearer {auth_token}"},
            )

        assert response.status_code == 201
        assert response.json()["status"] == "success"
        mock_push.assert_called_once()

    app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_create_lead_affiliate_mismatch(test_db, auth_token):
    async def override_get_db():
        async with test_db() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db

    lead_data = {
        "name": "Ivan",
        "phone": "+380501234567",
        "country": "UA",
        "offer_id": 1,
        "affiliate_id": 2,
    }

    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        response = await ac.post(
            "/lead", json=lead_data, headers={"Authorization": f"Bearer {auth_token}"}
        )

    assert response.status_code == 403
    assert "Affiliate ID mismatch" in response.json()["detail"]
    assert "token ID is 1" in response.json()["detail"]
    assert "request body has 2" in response.json()["detail"]

    app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_create_lead_unauthorized(test_db):
    lead_data = {
        "name": "Ivan",
        "phone": "+380501234567",
        "country": "UA",
        "offer_id": 1,
        "affiliate_id": 1,
    }

    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        response = await ac.post("/lead", json=lead_data)

    assert response.status_code == 401
