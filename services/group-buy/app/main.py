# =========================
# Standard Library Imports
# =========================
import asyncio
from datetime import datetime, timedelta, timezone
from typing import List

# =========================
# Third-Party Imports
# =========================
import grpc
import uvicorn
from fastapi import APIRouter, Depends, FastAPI, HTTPException, Request, status, Body
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from grpc import RpcError, StatusCode
from sqlalchemy.future import select
from sqlalchemy.orm import joinedload

# =========================
# Local Application Imports
# =========================
from app import models
from app.db import Base, AsyncSessionLocal, engine, get_session
from app.models import Group, GroupStatus, Participant, PendingGroup, PendingJoinGroup
from app.schemas import (
    GroupCreate,
    GroupJoin,
    GroupLeave,
    GroupOut,
    ParticipantOut,
    PaymentLinkOut,
    UserPaymentsOut,
)
from app.timers import *
from app.grpc_server.groupbuy_server import serve_grpc

# gRPC client stubs
from app.grpc_clients.catalog_client import *
from app.grpc_clients.delivery_client import *
from app.grpc_clients.payment_client import *
from app.grpc_clients.user_client import *

# gRPC proto definitions
from app.proto import groupbuy_pb2_grpc


from fastapi.middleware.cors import CORSMiddleware


# ---------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------

DEFAULT_SHIPPING_FEE = 20

app = FastAPI(title="GroupBuy Service")

router = APIRouter()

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


# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],  # or "http://localhost:3000"
#     allow_credentials=True,
#     allow_methods=["*"],  # ✅ includes OPTIONS
#     allow_headers=["*"],
# )


# ---------------------------------------------------------------------
# FastAPI Routes
# ---------------------------------------------------------------------
@app.get("/")
def root():
    """Health check endpoint."""
    return {"message": "GroupBuy service is running"}


# ---------------------------------------------------------------------
# Startup Event — create DB tables and launch gRPC server
# ---------------------------------------------------------------------
@app.on_event("startup")
async def startup_event():
    # Create tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("[DB] Tables created successfully")

    # Launch background gRPC server
    asyncio.create_task(serve_grpc())
    print("[Startup] gRPC server started in background")

    # Launch expiry checker
    asyncio.create_task(schedule_group_expiry_checker())


@app.get("/health")
async def health():
    return {"status": "ok"}


# -----------------------------------------------------------------------------------------------------------------------------#
# UI -> Groupbuy (returns Escrow Payment Link to UI)
@router.post("/group/payment-session")
async def create_payment_session(
    body: GroupCreate, session: AsyncSession = Depends(get_session)
):
    """
    Step 1: Create an escrow payment session (no group yet)
    Returns a payment link to frontend.
    """
    # 1. Validate user
    try:
        print("[DEBUG] body.user_id =", body.user_id, type(body.user_id))
        user_info = get_user_by_id(body.user_id)
        print("[DEBUG] user_info =", user_info)
    except RpcError as e:
        if e.code() == StatusCode.NOT_FOUND:
            raise HTTPException(status_code=404, detail="User not found")
        raise HTTPException(status_code=503, detail="User service unavailable")

    # 2. Validate product availability
    try:
        # dont have to run check_stock() since reserve_stock() will return unavailable if not available
        # Reserve stock immediately to avoid race conditions
        reserve_response = reserve_stock(body.product_id, body.product_quantity)
        if not reserve_response.available:
            raise HTTPException(status_code=400, detail="Stock could not be reserved")

        # fetch product details after reserving, so its consistent
        print("[DEBUG] body.product_id =", body.product_id, type(body.product_id))
        product = get_product_details(body.product_id)
    except RpcError:
        raise HTTPException(status_code=503, detail="Catalog service unavailable")

    # 3. Calculate deposit (share of shipping fee)
    deposit_amount = DEFAULT_SHIPPING_FEE / body.max_participants

    # 3.5 Create a temporary pending record where it stores necessary information that cant be fetched in payment_callback()
    pending_create = PendingGroup(
        user_id=body.user_id,
        product_id=body.product_id,
        product_quantity=body.product_quantity,
        max_participants=body.max_participants,
        deposit_amount=deposit_amount,
    )
    session.add(pending_create)
    await session.commit()
    await session.refresh(pending_create)

    try:
        print("[DEBUG] Before user_address =", user_info.id)
        # 4. Get payment link from Payment Service
        user_address = get_user_address(user_info.id)
        print("[DEBUG] user_address =", user_address)

        print("[DEBUG] Step 3: Before calling get_payment_link()")
        print("buyer_email:", user_info.email)
        print("seller_email:", product.seller_email)
        print("group_buy_id:", pending_create.temp_id)
        print("total_price:", deposit_amount)
        print("item_title:", product.name)
        print("user_address object:", user_address)
        print("user_address.street:", getattr(user_address, "street", None))
        print("user_address.city:", getattr(user_address, "city", None))
        print("user_address.state:", getattr(user_address, "state", None))
        print("user_address.country:", getattr(user_address, "country", None))
        print("user_address.post_code:", getattr(user_address, "postal_code", None))
        success, message, payment_link = get_payment_link(
            buyer_email=user_info.email,
            seller_email=product.seller_email,
            # we use pending_group.temp_id bcus at this point, there is no group_id -> there is no group created yet
            # therefore, we give payment the temp_id so that when we create the group in the callback function, it can use
            # this temp record to take relevant information like product quantity requested by user
            group_buy_id=pending_create.temp_id,
            total_price=deposit_amount,
            item_title=product.name,
            address={
                "line1": user_address.street,
                "city": user_address.city,
                "state": user_address.state,
                "country": user_address.country,
                "post_code": user_address.postal_code,
            },
            trans_type="DEPOSIT",
        )
        print("[DEBUG] success =", success)
        if not success:
            release_stock(body.product_id, body.product_quantity)
            raise HTTPException(
                status_code=400, detail=f"Escrow creation failed: {message}"
            )

        # add payment link to pending group
        pending_create.payment_link_deposit = payment_link
        print("[DEBUG] payment_link =", payment_link)
        await session.commit()

    except (RpcError, Exception) as e:
        # Release reserved stock on any failure (e.g., Payment or UserService unavailable)
        try:
            release_stock(body.product_id, body.product_quantity)
        except Exception as release_error:
            print(f"[!] Failed to release reserved stock after error: {release_error}")
        raise HTTPException(status_code=503, detail="Payment service unavailable")

    # 5. Optionally store temporary info for callback correlation (in DB or cache)
    # Example: store in PendingGroup table or Redis
    # await cache.set(user_info.email, body.json(), expire=600)

    return {
        "temp_id": pending_create.temp_id,
        "payment_link": payment_link,
        "deposit_amount": deposit_amount,
        "message": "Proceed to complete deposit payment via provided escrow link.",
    }


# -----------------------------------------------------------------------------------------------------------------------------#
# UI -> GroupBuy (returns Escrow Payment Link for joining an existing group)
@router.post("/group/join-payment-session")
async def join_group_payment_session(
    body: GroupJoin, session: AsyncSession = Depends(get_session)
):
    """
    Step 1: Create an escrow payment session for joining an existing GroupBuy.
    Returns a payment link to frontend
    """

    # 1. Validate user existence
    try:
        user_info = get_user_by_id(body.user_id)
    except RpcError as e:
        if e.code() == StatusCode.NOT_FOUND:
            raise HTTPException(status_code=404, detail="User not found")
        raise HTTPException(status_code=503, detail="User service unavailable")

    # 2. Validate that the group exists and is open
    group = await session.get(Group, body.group_id)
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")
    if group.status != GroupStatus.OPEN:
        raise HTTPException(status_code=400, detail="Group is not open for joining")
    if group.current_participants >= group.max_participants:
        raise HTTPException(status_code=400, detail="Group is already full")

    # 3. Ensure user hasn’t already joined this group
    existing = await session.execute(
        select(Participant).where(
            Participant.group_id == body.group_id, Participant.user_id == body.user_id
        )
    )
    if existing.scalar():
        raise HTTPException(status_code=400, detail="User already joined this group")

    # 4. Validate product consistency
    if body.product_id != group.product_id:
        raise HTTPException(status_code=400, detail="Product ID mismatch with group")

    # 5. Reserve stock for the joining participant
    try:
        reserve_response = reserve_stock(body.product_id, body.product_quantity)
        if not reserve_response.available:
            raise HTTPException(status_code=400, detail="Stock could not be reserved")
    except RpcError:
        raise HTTPException(status_code=503, detail="Catalog service unavailable")

    # 6. Fetch product details (needed for payment link)
    try:
        product = get_product_details(body.product_id)
    except RpcError:
        # Release stock before failing
        release_stock(body.product_id, body.product_quantity)
        raise HTTPException(status_code=503, detail="Catalog service unavailable")

    # 7. Calculate deposit (equal share of shipping fee)
    deposit_amount = group.shipping_fee / group.max_participants

    # 8. Create a temporary pending join record
    pending_join = PendingJoinGroup(
        user_id=body.user_id,
        product_id=body.product_id,
        group_id=body.group_id,
        product_quantity=body.product_quantity,
        max_participants=group.max_participants,
        deposit_amount=deposit_amount,
    )
    session.add(pending_join)
    await session.commit()
    await session.refresh(pending_join)

    print("[DEBUG] Calling Payment Service...")
    print("buyer:", user_info.email)
    print("seller:", product.seller_email)
    print("temp id:", pending_join.temp_id)
    print("amount:", deposit_amount)

    # 9. Get payment link from Payment Service
    try:
        user_address = get_user_address(user_info.id)
        success, message, payment_link = get_payment_link(
            buyer_email=user_info.email,
            seller_email=product.seller_email,
            group_buy_id=pending_join.temp_id,
            total_price=deposit_amount,
            item_title=product.name,
            address={
                "line1": user_address.street,
                "city": user_address.city,
                "state": user_address.state,
                "country": user_address.country,
                "post_code": user_address.postal_code,
            },
            trans_type="DEPOSIT",
        )

        if not success:
            release_stock(body.product_id, body.product_quantity)
            raise HTTPException(
                status_code=400, detail=f"Escrow creation failed: {message}"
            )

        # add payment link to pending group
        pending_join.payment_link_deposit = payment_link
        await session.commit()

    except (RpcError, Exception) as e:
        # Always release reserved stock on any failure
        try:
            release_stock(body.product_id, body.product_quantity)
        except Exception as release_error:
            print(f"[!] Failed to release reserved stock after error: {release_error}")
        raise HTTPException(status_code=503, detail="Payment service unavailable")

    print("[DEBUG] Payment response:", success, message, payment_link)

    # 10. Return payment link to UI
    return {
        "temp_id": pending_join.temp_id,
        "payment_link": payment_link,
        "deposit_amount": deposit_amount,
        "message": f"Proceed to complete deposit payment to join group {group.id}.",
    }


# -----------------------------------------------------------------------------------------------------------------------------#
# UI → GroupBuy (Frontend Polling for Payment Status)
@router.post("/group/payment-status")
async def get_payment_status(
    body: dict = Body(...),
    session: AsyncSession = Depends(get_session),
):
    temp_id = body.get("temp_id")
    user_id = body.get("user_id")

    print("\n🔍 [DEBUG] Payment status check triggered")
    print(f"➡️ temp_id={temp_id}, user_id={user_id}")

    if not temp_id or not user_id:
        print("❌ Missing temp_id or user_id")
        return {"status": "ERROR", "message": "Missing temp_id or user_id"}

    # 1️⃣ Check if still pending (either PendingGroup or PendingJoinGroup)
    pending_create = await session.execute(
        select(PendingGroup).where(PendingGroup.temp_id == temp_id)
    )
    pending_create_record = pending_create.scalar_one_or_none()

    pending_join = await session.execute(
        select(PendingJoinGroup).where(PendingJoinGroup.temp_id == temp_id)
    )
    pending_join_record = pending_join.scalar_one_or_none()

    if pending_create_record:
        print("🟡 [DEBUG] Found PendingGroup record (CREATE flow still pending)")
        return {
            "status": "PENDING",
            "type": "CREATE_GROUP",
            "temp_id": temp_id,
            "message": "Payment still in progress for group creation.",
        }

    if pending_join_record:
        print("🟡 [DEBUG] Found PendingJoinGroup record (JOIN flow still pending)")
        return {
            "status": "PENDING",
            "type": "JOIN_GROUP",
            "temp_id": temp_id,
            "message": "Payment still in progress for joining group.",
        }

    print("🟡🟡🟡🟡🟡 [DEBUG] CHECKPOINT 1")
    # 2️⃣ Check if user created a new group
    group_result = await session.execute(
        select(Group).where(Group.pending_group_id == temp_id)
    )
    group = group_result.scalar_one_or_none()

    print("🟡🟡🟡🟡🟡 [DEBUG] CHECKPOINT 2")

    if group:
        print(
            f"✅ [DEBUG] Found Group with pending_group_id={temp_id} → creation successful"
        )
        return {
            "status": "SUCCESS",
            "type": "CREATE_GROUP",
            "group_id": group.id,
            "temp_id": temp_id,
            "redirect_url": "http://squadshop-frontend.s3-website-ap-southeast-1.amazonaws.com/payment/success",
            "message": "Payment confirmed. Group created successfully.",
        }

    print("🟡🟡🟡🟡🟡 [DEBUG] CHECKPOINT 3")

    # 3️⃣ Check if user joined an existing group successfully
    result = await session.execute(
        select(Participant)
        .where(Participant.user_id == int(user_id))
        .where(Participant.deposit_paid == True)
    )
    participants = result.scalars().all()

    print(f"🟡🟡🟡🟡🟡 [DEBUG] CHECKPOINT 4, participants are {participants}")

    for participant in participants:
        if str(participant.pending_temp_id) == str(temp_id):
            print(
                f"✅ [DEBUG] Found Participant(user_id={user_id}) → join successful in group_id={participant.group_id}"
            )
            return {
                "status": "SUCCESS",
                "type": "JOIN_GROUP",
                "group_id": participant.group_id,
                "temp_id": temp_id,
                "redirect_url": "http://squadshop-frontend.s3-website-ap-southeast-1.amazonaws.com/payment/success",
                "message": "Payment confirmed. Joined group successfully.",
            }

    # 4️⃣ Fallback - nothing pending or completed
    print("⚠️ [DEBUG] No pending or completed records found.")
    return {
        "status": "UNKNOWN",
        "temp_id": temp_id,
        "message": "No pending or completed payment found for this ID.",
    }


# -----------------------------------------------------------------------------------------------------------------------------#
# Get all Groupbuys
@router.get("/group/all", response_model=List[GroupOut], tags=["GroupBuy"])
async def get_all_groupbuys(session: AsyncSession = Depends(get_session)):
    """
    Fetch all existing GroupBuys with their participants.
    """
    result = await session.execute(
        select(Group).options(selectinload(Group.participants))
    )
    groups = result.scalars().unique().all()

    if not groups:
        raise HTTPException(status_code=404, detail="No GroupBuys found")

    return [
        GroupOut(
            id=g.id,
            product_id=g.product_id,
            start_time=g.start_time.isoformat() if g.start_time else None,
            expiry_time=g.expiry_time.isoformat() if g.expiry_time else None,
            status=g.status.value if hasattr(g.status, "value") else g.status,
            max_participants=g.max_participants,
            current_participants=g.current_participants,
            participants=[
                ParticipantOut(
                    id=p.id,
                    user_id=p.user_id,
                    deposit_paid=bool(p.deposit_paid),
                    balance_paid=bool(p.balance_paid),
                )
                for p in g.participants
            ],
            shipping_fee=float(g.shipping_fee) if g.shipping_fee else 0.0,
            seller_email=g.seller_email,
        )
        for g in groups
    ]


# -----------------------------------------------------------------------------------------------------------------------------#
# Get Groupbuy by its ID
@router.get("/group/{group_id}", response_model=GroupOut, tags=["GroupBuy"])
async def get_group_by_id(group_id: int, session: AsyncSession = Depends(get_session)):
    """
    Retrieve a single GroupBuy by its ID, including participants.
    """
    stmt = (
        select(Group)
        .options(selectinload(Group.participants))
        .where(Group.id == group_id)
    )

    result = await session.execute(stmt)
    group = result.scalars().first()

    if not group:
        raise HTTPException(
            status_code=404, detail=f"GroupBuy with ID {group_id} not found"
        )

    return GroupOut(
        id=group.id,
        product_id=group.product_id,
        start_time=group.start_time,
        expiry_time=group.expiry_time,
        status=group.status.value,
        max_participants=group.max_participants,
        current_participants=group.current_participants,
        participants=[
            ParticipantOut(
                id=p.id,
                user_id=p.user_id,
                deposit_paid=p.deposit_paid,
                balance_paid=p.balance_paid,
            )
            for p in group.participants
        ],
        shipping_fee=group.shipping_fee,
        seller_email=group.seller_email,
    )


# -----------------------------------------------------------------------------------------------------------------------------#


@router.get("/group/user/{user_id}", response_model=List[GroupOut], tags=["GroupBuy"])
async def get_user_groups(user_id: int, session: AsyncSession = Depends(get_session)):
    """
    Fetch all GroupBuys a specific user has participated in.
    """
    result = await session.execute(
        select(Group).join(Participant).where(Participant.user_id == user_id)
    )
    groups = result.scalars().unique().all()

    if not groups:
        raise HTTPException(status_code=404, detail="User has not joined any groups")

    return [
        GroupOut(
            id=g.id,
            product_id=g.product_id,
            start_time=g.start_time,
            expiry_time=g.expiry_time,
            status=g.status.value,
            max_participants=g.max_participants,
            current_participants=g.current_participants,
            participants=[
                ParticipantOut(
                    id=p.id,
                    user_id=p.user_id,
                    deposit_paid=p.deposit_paid,
                    balance_paid=p.balance_paid,
                )
                for p in g.participants
            ],
            shipping_fee=g.shipping_fee,
            seller_email=g.seller_email,
        )
        for g in groups
    ]


# -----------------------------------------------------------------------------------------------------------------------------#
@router.get("/group/search", response_model=List[GroupOut], tags=["GroupBuy"])
async def search_groups(
    product_name: str | None = None,
    status: str | None = None,
    seller_email: str | None = None,
    session: AsyncSession = Depends(get_session),
):
    """
    Search groupbuys by optional filters: product name, status, or seller email.
    """
    query = select(Group)
    if product_name:
        query = query.where(Group.product_name.ilike(f"%{product_name}%"))
    if status:
        query = query.where(Group.status == status)
    if seller_email:
        query = query.where(Group.seller_email == seller_email)

    result = await session.execute(query)
    groups = result.scalars().unique().all()

    return [
        GroupOut(
            id=g.id,
            product_id=g.product_id,
            start_time=g.start_time,
            expiry_time=g.expiry_time,
            status=g.status.value,
            max_participants=g.max_participants,
            current_participants=g.current_participants,
            participants=[
                ParticipantOut(
                    id=p.id,
                    user_id=p.user_id,
                    deposit_paid=p.deposit_paid,
                    balance_paid=p.balance_paid,
                )
                for p in g.participants
            ],
            shipping_fee=g.shipping_fee,
            seller_email=g.seller_email,
        )
        for g in groups
    ]


# -----------------------------------------------------------------------------------------------------------------------------#
# Retrieve latest payment link
@router.get(
    "/users/{user_id}/payment-links", response_model=UserPaymentsOut, tags=["GroupBuy"]
)
async def get_all_payment_links_for_user(
    user_id: int, session: AsyncSession = Depends(get_session)
):
    result = await session.execute(
        select(Participant)
        .options(joinedload(Participant.group))
        .where(Participant.user_id == user_id)
    )
    participants = result.scalars().all()

    if not participants:
        raise HTTPException(status_code=404, detail="User is not in any group")

    payments = []
    for p in participants:
        group = p.group
        status_str = str(group.status)  # normalize for safe comparison

        # --------------------------
        # Determine payment status
        # --------------------------
        if p.balance_paid:
            payment_status = "Paid"

        elif status_str in [GroupStatus.FINALISED.value, "FINALISED"]:
            payment_status = "Balance Payment Pending"

        elif status_str in [GroupStatus.OPEN.value, "OPEN"]:
            payment_status = "Groupbuy not finalised yet"

        elif status_str in [GroupStatus.CANCELLED.value, "CANCELLED"]:
            payment_status = "Groupbuy cancelled"

        elif status_str in [GroupStatus.REFUNDED.value, "REFUNDED"]:
            payment_status = "Refunded"

        elif status_str in [GroupStatus.COMPLETED.value, "COMPLETED"]:
            payment_status = "Groupbuy completed"

        else:
            payment_status = "Unknown status"

        # --------------------------
        # Append formatted response
        # --------------------------
        payments.append(
            {
                "group_id": group.id,
                "group_name": group.product_name,
                "group_status": (
                    group.status.value
                    if hasattr(group.status, "value")
                    else group.status
                ),
                "payment_status": payment_status,
                "payment_link": None if p.balance_paid else p.payment_link_full,
                "amount_due": float(p.balance_amount or 0.0),
                "temp_id": getattr(p, "pending_temp_id", None),
            }
        )

    return {"user_id": user_id, "payments": payments}


# -----------------------------------------------------------------------------------------------------------------------------#
@router.post("/group/leave")
async def leave_group(body: GroupLeave, session: AsyncSession = Depends(get_session)):
    """
    Allows a participant to leave an existing group before finalization.
    Initiates a refund request (asynchronous).
    Actual refund confirmation and cleanup handled in PaymentCallback().
    """

    print("\n🧩 [DEBUG] leave_group() called")
    print(f"➡️ user_id={body.user_id}, group_id={body.group_id}")

    # 1️⃣ Validate user
    try:
        print("🔍 [DEBUG] Fetching user info from User Service...")
        user_info = get_user_by_id(body.user_id)
        print(f"✅ [DEBUG] Retrieved user: id={user_info.id}, email={user_info.email}")
    except RpcError as e:
        print(f"❌ [DEBUG] RPC error from User Service: {e}")
        if e.code() == StatusCode.NOT_FOUND:
            raise HTTPException(status_code=404, detail="User not found")
        raise HTTPException(status_code=503, detail="User service unavailable")

    # 2️⃣ Validate group
    print("🔍 [DEBUG] Fetching group from database...")
    group = await session.get(Group, body.group_id)
    if not group:
        print("❌ [DEBUG] Group not found.")
        raise HTTPException(status_code=404, detail="Group not found")

    print(f"✅ [DEBUG] Found group id={group.id}, status={group.status}")
    if group.status != GroupStatus.OPEN:
        print(f"⚠️ [DEBUG] Group status={group.status} not OPEN — cannot leave.")
        raise HTTPException(status_code=400, detail="Group is not open for leaving")

    # 3️⃣ Find participant record
    print("🔍 [DEBUG] Searching for participant record...")
    result = await session.execute(
        select(Participant).where(
            Participant.group_id == body.group_id, Participant.user_id == body.user_id
        )
    )
    participant = result.scalar_one_or_none()
    if not participant:
        print("❌ [DEBUG] Participant record not found for this user/group.")
        raise HTTPException(status_code=400, detail="User not part of this group")

    print(
        f"✅ [DEBUG] Found participant id={participant.id}, deposit_paid={participant.deposit_paid}"
    )
    if not participant.deposit_paid:
        print("⚠️ [DEBUG] Deposit not paid, cannot initiate refund.")
        raise HTTPException(status_code=400, detail="Deposit not paid, cannot refund")

    # 4️⃣ Initiate refund (async confirmation later)
    print(
        f"💸 [DEBUG] Initiating refund via Payment Service, User email = {user_info.email}, Group buy ID = {group.id}, Participant ID = {participant.id}"
    )
    try:
        success, message = refund_payment(
            buyer_email_list=[user_info.email],  # updated proto uses repeated field
            group_buy_id=group.id,
            trans_type="DEPOSIT",
        )
        print(f"🧾 [DEBUG] Refund result → success={success}, message={message}")
        if not success:
            print("❌ [DEBUG] Refund initiation failed at Payment Service.")
            raise HTTPException(
                status_code=503, detail=f"Refund initiation failed: {message}"
            )
    except RpcError as e:
        print(f"❌ [DEBUG] RPC error during refund_payment(): {e}")
        raise HTTPException(status_code=503, detail="Payment service unavailable")

    # 5️⃣ Mark participant as pending refund
    print(f"🟡 [DEBUG] Marking participant id={participant.id} as pending_refund=True")
    participant.pending_refund = True
    await session.commit()
    print(
        f"✅ [DEBUG] Commit successful. Refund process initiated for user={user_info.email}"
    )

    return {
        "status": "pending",
        "message": f"Refund initiated for {user_info.email}. Awaiting confirmation from Payment Service.",
        "group_id": group.id,
    }


# -----------------------------------------------------------------------------------------------------------------------------#

app.include_router(router)
