import pytest
import json
from unittest.mock import patch, AsyncMock
from app.core_service.worker import process_leads
from app.shared.models import Lead
from sqlalchemy.future import select


@pytest.mark.asyncio
async def test_worker_deduplication(test_db):
    lead_data = {
        "name": "Ivan",
        "phone": "+380501234567",
        "country": "UA",
        "offer_id": 1,
        "affiliate_id": 1,
    }

    mock_redis = AsyncMock()
    mock_redis.brpop.return_value = ("leads_queue", json.dumps(lead_data))

    with patch("app.core_service.worker.redis_client", mock_redis), patch(
        "app.core_service.worker.async_session", test_db
    ):

        await process_leads(run_once=True)

    async with test_db() as session:
        result = await session.execute(select(Lead))
        leads = result.scalars().all()
        assert len(leads) == 1
        assert leads[0].name == "Ivan"

    # Try to add the same lead again (should be skipped due to deduplication)
    mock_redis.brpop.return_value = ("leads_queue", json.dumps(lead_data))
    with patch("app.core_service.worker.redis_client", mock_redis), patch(
        "app.core_service.worker.async_session", test_db
    ):
        await process_leads(run_once=True)

    async with test_db() as session:
        result = await session.execute(select(Lead))
        leads = result.scalars().all()
        assert len(leads) == 1  # Still 1


@pytest.mark.asyncio
async def test_worker_save_new_lead(test_db):
    lead_data = {
        "name": "Maria",
        "phone": "+380509998877",
        "country": "UA",
        "offer_id": 1,
        "affiliate_id": 1,
    }

    mock_redis = AsyncMock()
    mock_redis.brpop.return_value = ("leads_queue", json.dumps(lead_data))

    with patch("app.core_service.worker.redis_client", mock_redis), patch(
        "app.core_service.worker.async_session", test_db
    ):

        await process_leads(run_once=True)

    async with test_db() as session:
        result = await session.execute(select(Lead))
        leads = result.scalars().all()
        maria = [l for l in leads if l.name == "Maria"]
        assert len(maria) == 1
