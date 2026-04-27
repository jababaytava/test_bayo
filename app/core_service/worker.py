import asyncio
import json
from datetime import datetime, timedelta
from sqlalchemy.future import select
from sqlalchemy import and_
from app.shared.db import async_session
from app.shared.models import Lead
from app.shared.redis_client import redis_client, REDIS_URL


async def process_leads(run_once=False):
    print(f"Worker started (connecting to Redis at {REDIS_URL})...")
    while True:
        try:
            # Check connection first
            try:
                await redis_client.ping()
            except Exception as e:
                print(f"Redis connection error: {e}. Retrying in 5 seconds...")
                await asyncio.sleep(5)
                continue

            result = await redis_client.brpop("leads_queue", timeout=5)
            if result is None:
                if run_once:
                    break
                continue

            _, data = result
            lead_data = json.loads(data)

            async with async_session() as session:
                ten_minutes_ago = datetime.utcnow() - timedelta(minutes=10)

                query = select(Lead).where(
                    and_(
                        Lead.name == lead_data["name"],
                        Lead.phone == lead_data["phone"],
                        Lead.offer_id == lead_data["offer_id"],
                        Lead.affiliate_id == lead_data["affiliate_id"],
                        Lead.created_at >= ten_minutes_ago,
                    )
                )

                result = await session.execute(query)
                existing_lead = result.scalar_one_or_none()

                if existing_lead:
                    print(
                        f"Duplicate lead found: {lead_data['name']} - {lead_data['phone']}. Skipping."
                    )
                    if run_once:
                        break
                    continue

                new_lead = Lead(
                    name=lead_data["name"],
                    phone=lead_data["phone"],
                    country=lead_data["country"],
                    offer_id=lead_data["offer_id"],
                    affiliate_id=lead_data["affiliate_id"],
                )
                session.add(new_lead)
                await session.commit()
                print(f"Lead saved: {lead_data['name']}")

            if run_once:
                break

        except Exception as e:
            if isinstance(e, asyncio.CancelledError):
                raise e
            print(f"Worker unexpected error: {e}")
            if run_once:
                break
            await asyncio.sleep(1)


if __name__ == "__main__":
    asyncio.run(process_leads())
