import pytest
from httpx import ASGITransport, AsyncClient
from app.core_service.main import app
from app.shared.db import get_db
from app.shared.models import Lead
from datetime import datetime, timedelta


@pytest.mark.asyncio
async def test_get_leads_by_date(test_db, auth_token):
    async def override_get_db():
        async with test_db() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db

    async with test_db() as session:
        lead1 = Lead(
            name="L1",
            phone="123",
            country="UA",
            offer_id=1,
            affiliate_id=1,
            created_at=datetime.utcnow(),
        )
        lead2 = Lead(
            name="L2",
            phone="456",
            country="UA",
            offer_id=2,
            affiliate_id=1,
            created_at=datetime.utcnow() - timedelta(days=1),
        )
        session.add_all([lead1, lead2])
        await session.commit()

    date_from = (datetime.utcnow() - timedelta(days=2)).isoformat()
    date_to = (datetime.utcnow() + timedelta(days=1)).isoformat()

    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        response = await ac.get(
            f"/leads?date_from={date_from}&date_to={date_to}&group=date",
            headers={"Authorization": f"Bearer {auth_token}"},
        )

    assert response.status_code == 200
    data = response.json()
    assert data["total_count"] == 2
    assert data["grouping"] == "date"
    assert len(data["data"]) >= 1

    app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_get_leads_by_offer(test_db, auth_token):
    async def override_get_db():
        async with test_db() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db

    async with test_db() as session:
        lead1 = Lead(
            name="L1",
            phone="123",
            country="UA",
            offer_id=1,
            affiliate_id=1,
            created_at=datetime.utcnow(),
        )
        lead2 = Lead(
            name="L2",
            phone="456",
            country="UA",
            offer_id=1,
            affiliate_id=1,
            created_at=datetime.utcnow(),
        )
        session.add_all([lead1, lead2])
        await session.commit()

    date_from = (datetime.utcnow() - timedelta(days=1)).isoformat()
    date_to = (datetime.utcnow() + timedelta(days=1)).isoformat()

    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        response = await ac.get(
            f"/leads?date_from={date_from}&date_to={date_to}&group=offer",
            headers={"Authorization": f"Bearer {auth_token}"},
        )

    assert response.status_code == 200
    data = response.json()
    assert data["total_count"] == 2
    assert "1" in data["data"]
    assert data["data"]["1"]["count"] == 2

    app.dependency_overrides.clear()
