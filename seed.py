import asyncio
from app.shared.db import async_session, engine, Base
from app.shared.models import Affiliate, Offer
from app.shared.auth import create_access_token


async def seed_data():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_session() as session:
        affiliate = Affiliate(name="Test Name")
        session.add(affiliate)

        offer = Offer(name="Test Product")
        session.add(offer)

        await session.commit()
        await session.refresh(affiliate)

        token = create_access_token({"id": affiliate.id})
        print(f"Affiliate created with ID: {affiliate.id}")
        print(f"Offer created with ID: {offer.id}")
        print(f"JWT Token for affiliate: {token}")


if __name__ == "__main__":
    asyncio.run(seed_data())
