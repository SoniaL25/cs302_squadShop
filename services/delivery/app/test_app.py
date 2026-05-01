import asyncio
from datetime import datetime, timezone
from fastapi import FastAPI, Depends, HTTPException, Body
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

# import ONLY what we need, but NOT grpc_server, NOT timers
from app.db import get_session
from app.models import (
    Delivery,
    Recipient,
    DeliveryStatus,
    RecipientDeliveryStatus,
    RecipientConfirmStatus,
)
from app.schemas import (
    DeliveryCreate,
    DeliveryOut,
    RecipientOut,
    FailureReport,
    RecipientDecisionUpdate,
)
from app.events import (
    start_pending_window_if_all_delivered,
    apply_majority_confirm_if_any,
    apply_majority_fail_if_any,
)


def build_test_app():
    app = FastAPI(title="Delivery Service (Test Mode)")

    @app.get("/")
    async def root():
        return {"message": "Delivery service is running (TEST MODE)"}

    @app.post("/deliveries", response_model=DeliveryOut, status_code=201)
    async def create_delivery(
        body: DeliveryCreate, session: AsyncSession = Depends(get_session)
    ):
        # prevent duplicate groupbuy_id
        existing = await session.get(Delivery, body.groupbuy_id)
        if existing:
            raise HTTPException(status_code=409, detail="GroupBuy ID already exists")

        delivery = Delivery(
            groupbuy_id=body.groupbuy_id,
            product_id=body.product_id,
            product_name=body.product_name,
            total_recipients=len(body.recipients),
            status=DeliveryStatus.CREATED,
        )

        for r in body.recipients:
            recipient = Recipient(
                groupbuy_id=body.groupbuy_id,
                user_id=r.user_id,
                address_line1=r.address_line1,
                city=r.city,
                state=r.state,
                country=r.country,
                postal_code=r.postal_code,
                quantity=r.quantity,
            )
            delivery.recipients.append(recipient)

        session.add(delivery)
        await session.commit()

        # reload with recipients
        result = await session.execute(
            select(Delivery)
            .options(selectinload(Delivery.recipients))
            .where(Delivery.groupbuy_id == body.groupbuy_id)
        )
        delivery_full = result.unique().scalar_one()
        return delivery_full

    @app.get("/deliveries/{groupbuy_id}", response_model=DeliveryOut)
    async def get_delivery(
        groupbuy_id: str, session: AsyncSession = Depends(get_session)
    ):
        result = await session.execute(
            select(Delivery)
            .options(selectinload(Delivery.recipients))
            .where(Delivery.groupbuy_id == groupbuy_id)
        )
        delivery = result.unique().scalar_one_or_none()
        if not delivery:
            raise HTTPException(status_code=404, detail="Not found")
        return delivery

    @app.post("/deliveries/{groupbuy_id}/recipients/{user_id}/delivered")
    async def mark_delivered(
        groupbuy_id: str,
        user_id: str,
        session: AsyncSession = Depends(get_session),
    ):
        result = await session.execute(
            select(Recipient).where(
                Recipient.groupbuy_id == groupbuy_id, Recipient.user_id == user_id
            )
        )
        recipient = result.scalar_one_or_none()
        if not recipient:
            raise HTTPException(status_code=404, detail="Recipient not found")

        if recipient.delivery_status == RecipientDeliveryStatus.DELIVERED:
            return {"ok": True}  # idempotent

        recipient.delivery_status = RecipientDeliveryStatus.DELIVERED
        recipient.confirm_status = RecipientConfirmStatus.PENDING
        recipient.delivered_at = datetime.now(timezone.utc)

        await session.commit()

        # load the parent delivery with all recipients
        delivery_res = await session.execute(
            select(Delivery)
            .options(selectinload(Delivery.recipients))
            .where(Delivery.groupbuy_id == groupbuy_id)
        )
        delivery = delivery_res.unique().scalar_one_or_none()
        if not delivery:
            raise HTTPException(status_code=404, detail="Delivery not found")

        # apply state machine
        await start_pending_window_if_all_delivered(session, delivery)
        await apply_majority_confirm_if_any(session, delivery)
        await apply_majority_fail_if_any(session, delivery)

        return {"ok": True}

    @app.post("/deliveries/{groupbuy_id}/buyers/{user_id}/decision")
    async def buyer_decision(
        groupbuy_id: str,
        user_id: str,
        body: RecipientDecisionUpdate = Body(...),
        session: AsyncSession = Depends(get_session),
    ):
        result = await session.execute(
            select(Recipient).where(
                Recipient.groupbuy_id == groupbuy_id, Recipient.user_id == user_id
            )
        )
        recipient = result.scalar_one_or_none()
        if not recipient:
            raise HTTPException(status_code=404, detail="Recipient not found")

        if recipient.delivery_status != RecipientDeliveryStatus.DELIVERED:
            raise HTTPException(status_code=400, detail="Item not delivered yet")

        if recipient.confirm_status is None:
            raise HTTPException(status_code=400, detail="Confirmation not started")

        if recipient.confirm_status in (
            RecipientConfirmStatus.CONFIRM,
            RecipientConfirmStatus.FAIL,
        ):
            return {"ok": True}  # idempotent

        if body.decision not in (
            RecipientConfirmStatus.CONFIRM,
            RecipientConfirmStatus.FAIL,
        ):
            raise HTTPException(status_code=400, detail="Invalid decision")

        recipient.confirm_status = body.decision
        recipient.decided_at = datetime.now(timezone.utc)

        await session.commit()

        delivery_res = await session.execute(
            select(Delivery)
            .options(selectinload(Delivery.recipients))
            .where(Delivery.groupbuy_id == groupbuy_id)
        )
        delivery = delivery_res.unique().scalar_one_or_none()
        if not delivery:
            raise HTTPException(status_code=404, detail="Delivery not found")

        await apply_majority_confirm_if_any(session, delivery)
        await apply_majority_fail_if_any(session, delivery)

        return {"ok": True}

    return app
