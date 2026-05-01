# app/main.py
import asyncio
from datetime import datetime, timezone
from typing import Optional

from fastapi.middleware.cors import CORSMiddleware

from fastapi import FastAPI, Depends, HTTPException, Body
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session, init_engine, init_db
from app.grpc_server import start_grpc_server, stop_grpc_server
from app.timers import auto_decision_loop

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
    RecipientDecisionUpdate,
)

# Lightweight view model for the UI page
from pydantic import BaseModel
from datetime import datetime as dt
from typing import Optional as Opt


class BuyerDeliveryView(BaseModel):
    groupbuy_id: int
    product_name: str
    batch_status: str  # DeliveryStatus as string
    recipient_delivery_status: str  # RecipientDeliveryStatus as string
    recipient_confirm_status: Opt[
        str
    ]  # None | pending | confirm | fail | auto_confirm | auto_fail
    confirm_deadline: Opt[dt]


from app.events import (
    start_pending_window_if_all_delivered,
    apply_majority_confirm_if_any,
    apply_majority_fail_if_any,
    auto_deliver_all_recipients,
    AUTO_DELIVER_ON_CREATE,
)

# --------------------------- FastAPI app + CORS ---------------------------

app = FastAPI(title="Delivery Service (GroupBuy Linked)")

# CORS configuration
origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://squadshop-frontend.s3-website-ap-southeast-1.amazonaws.com",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --------------------------- Startup / Shutdown ---------------------------


@app.on_event("startup")
async def startup():
    # 1) DB engine/session
    init_engine()
    await init_db()

    # 2) gRPC server
    await start_grpc_server(host="[::]", port=50052)

    # 3) background “finalize at deadline” loop
    app.state._auto_loop = asyncio.create_task(auto_decision_loop())


@app.on_event("shutdown")
async def shutdown():
    await stop_grpc_server(grace=0)

    loop_task = getattr(app.state, "_auto_loop", None)
    if loop_task:
        loop_task.cancel()
        try:
            await loop_task
        except asyncio.CancelledError:
            pass
        print("[Timer] Auto-decision loop stopped 🛑")


@app.get("/")
async def root():
    return {"message": "Delivery service is running (GroupBuy-linked)"}


# ---------- Create Delivery ----------
# --------------------------- Helpers ---------------------------


async def _load_delivery_with_recipients(
    session: AsyncSession, groupbuy_id: int
) -> Optional[Delivery]:
    res = await session.execute(
        select(Delivery)
        .options(selectinload(Delivery.recipients))
        .where(Delivery.groupbuy_id == groupbuy_id)
    )
    return res.unique().scalar_one_or_none()


async def _handle_buyer_decision(
    groupbuy_id: int,
    user_id: int,
    body: RecipientDecisionUpdate,
    session: AsyncSession,
):
    print(
        f"\n🧾 [START] Handling buyer decision for groupbuy_id={groupbuy_id}, user_id={user_id}"
    )
    print(f"➡️  Incoming decision: {body.decision}")

    # 1️⃣ Find recipient
    print("🔍 Looking up recipient record...")
    r_res = await session.execute(
        select(Recipient).where(
            Recipient.groupbuy_id == groupbuy_id, Recipient.user_id == user_id
        )
    )
    recipient = r_res.scalar_one_or_none()

    if not recipient:
        print("❌ [ERROR] Recipient not found in database.")
        raise HTTPException(status_code=404, detail="Recipient not found")

    print(
        f"✅ Found recipient for user_id={user_id} with current delivery_status={recipient.delivery_status}, confirm_status={recipient.confirm_status}"
    )

    # 2️⃣ Must be delivered before deciding
    if recipient.delivery_status != RecipientDeliveryStatus.DELIVERED:
        print("🚫 [BLOCK] Recipient item not yet delivered — cannot confirm/fail.")
        raise HTTPException(status_code=400, detail="Item not delivered yet")

    # 3️⃣ Must be in PENDING confirmation window
    if recipient.confirm_status is None:
        print("🚫 [BLOCK] Confirmation window not started for this recipient.")
        raise HTTPException(status_code=400, detail="Confirmation not started")

    # 4️⃣ Already decided → idempotent return
    if recipient.confirm_status in (
        RecipientConfirmStatus.CONFIRM,
        RecipientConfirmStatus.FAIL,
        getattr(RecipientConfirmStatus, "AUTO_CONFIRM", RecipientConfirmStatus.CONFIRM),
        getattr(RecipientConfirmStatus, "AUTO_FAIL", RecipientConfirmStatus.FAIL),
    ):
        print(
            f"ℹ️  [INFO] Recipient already decided: {recipient.confirm_status.value} — skipping update."
        )
        return {"ok": True, "status": recipient.confirm_status.value}

    # 5️⃣ Validate new decision
    if body.decision not in (
        RecipientConfirmStatus.CONFIRM,
        RecipientConfirmStatus.FAIL,
    ):
        print(f"❌ [ERROR] Invalid decision input: {body.decision}")
        raise HTTPException(status_code=400, detail="Invalid decision")

    # 6️⃣ Apply decision
    print(f"🖊️  Applying new decision → {body.decision.value}")
    recipient.confirm_status = body.decision
    recipient.decided_at = datetime.now(timezone.utc)
    await session.commit()
    print(
        f"💾 [DB COMMIT] Decision recorded successfully at {recipient.decided_at.isoformat()}"
    )

    # 7️⃣ Reload full delivery batch for majority computation
    print("🔁 Reloading delivery with all recipients to recompute majority status...")
    delivery = await _load_delivery_with_recipients(session, groupbuy_id)
    if not delivery:
        print("❌ [ERROR] Delivery not found while recomputing majority.")
        raise HTTPException(status_code=404, detail="Delivery not found")

    # 8️⃣ Re-evaluate majority outcomes
    print("📊 Evaluating majority confirmation/failure conditions...")
    confirmed = await apply_majority_confirm_if_any(session, delivery)
    failed = await apply_majority_fail_if_any(session, delivery)

    if confirmed:
        print("✅ [SUCCESS] Delivery majority confirmed — marked as SUCCESS.")
    elif failed:
        print("❌ [FAILURE] Delivery majority failed — marked as FAILED.")
    else:
        print("⏳ [PENDING] No majority yet — waiting for more recipient decisions.")

    # 9️⃣ Wrap up
    print(
        f"🏁 [COMPLETE] Buyer decision processed → {recipient.confirm_status.value}\n"
    )
    return {"ok": True, "decision": recipient.confirm_status.value}


# --------------------------- Create / Read Delivery ---------------------------


@app.post("/deliveries", response_model=DeliveryOut, status_code=201)
async def create_delivery(
    body: DeliveryCreate, session: AsyncSession = Depends(get_session)
):
    # Prevent duplicate PK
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
        delivery.recipients.append(
            Recipient(
                groupbuy_id=body.groupbuy_id,
                user_id=r.user_id,
                address_line1=r.address_line1,
                city=r.city,
                state=r.state,
                country=r.country,
                postal_code=r.postal_code,
                quantity=r.quantity,
            )
        )

    session.add(delivery)
    await session.commit()

    # Auto mark delivered on create (if enabled)
    if AUTO_DELIVER_ON_CREATE:
        await auto_deliver_all_recipients(session, delivery)

    # Return fully-loaded object
    full = await _load_delivery_with_recipients(session, body.groupbuy_id)
    return full


@app.get("/deliveries/{groupbuy_id}", response_model=DeliveryOut)
async def get_delivery(groupbuy_id: int, session: AsyncSession = Depends(get_session)):
    delivery = await _load_delivery_with_recipients(session, groupbuy_id)
    if not delivery:
        raise HTTPException(status_code=404, detail="Not found")
    return delivery


# --------------------------- UI endpoints ---------------------------


@app.get(
    "/ui/deliveries/{groupbuy_id}/buyers/{user_id}",
    response_model=BuyerDeliveryView,
    tags=["UI"],
)
async def ui_get_buyer_delivery(
    groupbuy_id: int, user_id: int, session: AsyncSession = Depends(get_session)
):
    delivery = await _load_delivery_with_recipients(session, groupbuy_id)
    if not delivery:
        raise HTTPException(status_code=404, detail="Delivery not found")

    recipient = next((r for r in delivery.recipients if r.user_id == user_id), None)
    if not recipient:
        raise HTTPException(status_code=404, detail="Recipient not found")

    # Gate: only show decision page once delivered
    if recipient.delivery_status != RecipientDeliveryStatus.DELIVERED:
        raise HTTPException(status_code=409, detail="Not delivered yet")

    return BuyerDeliveryView(
        groupbuy_id=delivery.groupbuy_id,
        product_name=delivery.product_name,
        batch_status=delivery.status.value,
        recipient_delivery_status=recipient.delivery_status.value,
        recipient_confirm_status=(
            recipient.confirm_status.value if recipient.confirm_status else None
        ),
        confirm_deadline=delivery.confirm_deadline,
    )


# Legacy decision route (internal/back-compat)
@app.post("/deliveries/{groupbuy_id}/buyers/{user_id}/decision")
async def buyer_decision(
    groupbuy_id: int,
    user_id: int,
    body: RecipientDecisionUpdate = Body(...),
    session: AsyncSession = Depends(get_session),
):
    return await _handle_buyer_decision(groupbuy_id, user_id, body, session)


# UI-friendly decision route (same logic, clearer path/tag)
@app.post("/ui/deliveries/{groupbuy_id}/buyers/{user_id}/decision", tags=["UI"])
async def ui_buyer_decision(
    groupbuy_id: int,
    user_id: int,
    body: RecipientDecisionUpdate = Body(...),
    session: AsyncSession = Depends(get_session),
):
    return await _handle_buyer_decision(groupbuy_id, user_id, body, session)


# --------------------------- Local dev runner ---------------------------

if __name__ == "__main__":
    import os
    import uvicorn
    from dotenv import load_dotenv

    load_dotenv()
    port = int(os.getenv("PORT", 8085))
    uvicorn.run("app.main:app", host="0.0.0.0", port=port, reload=True)
