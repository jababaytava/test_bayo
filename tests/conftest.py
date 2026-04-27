import pytest
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from app.shared.db import Base
from app.shared.models import Affiliate, Offer
from app.shared.auth import create_access_token
import pytest_asyncio

TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest_asyncio.fixture
async def test_db():
    engine = create_async_engine(TEST_DATABASE_URL)
    async_session = async_sessionmaker(
        engine, expire_on_commit=False, class_=AsyncSession
    )

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_session() as session:
        affiliate = Affiliate(id=1, name="Test Affiliate")
        offer = Offer(id=1, name="Test Offer")
        session.add_all([affiliate, offer])
        await session.commit()

    yield async_session

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest.fixture
def auth_token():
    return create_access_token({"id": 1})


@pytest.fixture
def invalid_auth_token():
    return create_access_token({"id": 999})
