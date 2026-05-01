import asyncio
from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models import Delivery, DeliveryStatus
from app.db import SessionLocal
from app.events import finalize_at_deadline

CHECK_INTERVAL_SECONDS = 30


async def auto_decision_loop():
    """
    Periodic background task that finalizes deliveries whose confirm_deadline has passed.
    This should run once in the background for the entire app lifecycle.
    """
    print("[Timer] Auto-decision loop started ")

    while True:
        try:
            # pull SessionLocal at runtime, not import-time
            from app.db import SessionLocal, init_engine

            # safety: if startup order was weird and SessionLocal is still None, init it here
            if SessionLocal is None:
                init_engine()

            # now SessionLocal should be a valid async session factory
            async with SessionLocal() as session:
                now = datetime.now(timezone.utc)

                result = await session.execute(
                    select(Delivery)
                    .options(selectinload(Delivery.recipients))
                    .where(
                        Delivery.status == DeliveryStatus.PENDING_WINDOW,
                        Delivery.confirm_deadline <= now,
                    )
                )
                deliveries = result.scalars().unique().all()

                if deliveries:
                    print(
                        f"[Timer] Found {len(deliveries)} expired deliveries at {now.isoformat()}"
                    )

                for d in deliveries:
                    await finalize_at_deadline(session, d)

        except Exception as e:
            print(f"[Timer] Error in auto_decision_loop: {e!r}")

        await asyncio.sleep(CHECK_INTERVAL_SECONDS)
