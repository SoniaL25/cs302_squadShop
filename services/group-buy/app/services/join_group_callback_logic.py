from sqlalchemy import select
from sqlalchemy.orm import selectinload
from datetime import datetime, timezone
from app.models import Group, Participant, PendingGroup, GroupStatus, PendingJoinGroup
from app.grpc_clients.user_client import (
    get_user_by_email,
    get_user_by_id,
    get_user_address,
)
from app.grpc_clients.catalog_client import get_product_details, release_stock
from app.grpc_clients.delivery_client import create_delivery_order
from app.grpc_clients.payment_client import update_group_buy_id
from grpc import RpcError


async def process_join_group_callback_logic(
    session, buyer_email: str, group_id: int, payment_status: str
):
    print(f"\n[DEBUG] =============================")
    print(f"[DEBUG] process_join_group_callback_logic() CALLED")
    print(f"[DEBUG] buyer_email: {buyer_email}")
    print(f"[DEBUG] group_id (as temp_id): {group_id}")
    print(f"[DEBUG] payment_status: {payment_status}")
    print(f"[DEBUG] =============================\n")

    # 1️⃣ Get user info
    print(f"[DEBUG] Step 1: Fetching user info for {buyer_email}...")
    user_info = get_user_by_email(buyer_email)
    print(f"[DEBUG] user_info fetched: {user_info}")

    temp_id = group_id
    print(f"[DEBUG] temp_id set to {temp_id}")

    # 2️⃣ Get pending join record
    print(f"[DEBUG] Step 2: Fetching PendingJoinGroup with temp_id={temp_id}...")
    pending = await session.execute(
        select(PendingJoinGroup).where(PendingJoinGroup.temp_id == temp_id)
    )
    pending_join = pending.scalar_one_or_none()
    print(f"[DEBUG] PendingJoinGroup record found: {pending_join is not None}")
    if pending_join:
        print(
            f"[DEBUG] pending_join.id={pending_join.id}, user_id={pending_join.user_id}, "
            f"product_id={pending_join.product_id}, deposit_amount={pending_join.deposit_amount}"
        )
    if not pending_join:
        print("[ERROR] Pending join record not found!")
        raise Exception("Pending join record not found")

    # 3️⃣ Handle failed payment
    print(f"[DEBUG] Step 3: Checking payment status = {payment_status}")
    if payment_status != "SUCCESS":
        print(
            "[WARN] Payment not successful. Releasing stock and cleaning up pending join..."
        )
        release_stock(pending_join.product_id, pending_join.product_quantity)
        await session.delete(pending_join)
        await session.commit()
        print("[DEBUG] Cleanup complete after failed payment.")
        raise Exception("Payment not successful")

    # 4️⃣ Get group
    print(f"[DEBUG] Step 4: Fetching Group with id={pending_join.group_id}...")
    group = await session.get(Group, pending_join.group_id)
    print(f"[DEBUG] Group found: {group is not None}")
    if not group:
        print("[ERROR] Group not found!")
        raise Exception("Group not found")
    print(
        f"[DEBUG] Group status: {group.status}, current_participants: {group.current_participants}"
    )

    if group.status != GroupStatus.OPEN:
        print("[ERROR] Group not open for joining!")
        raise Exception("Group is not open for joining")

    # 5️⃣ Add participant
    print("[DEBUG] Step 5: Creating Participant record...")
    participant = Participant(
        group_id=group.id,
        user_id=user_info.id,
        deposit_paid=True,
        deposit_amount=pending_join.deposit_amount,
        quantity_held=pending_join.product_quantity,
        joined_at=datetime.now(timezone.utc),
        deposit_time=datetime.now(timezone.utc),
        balance_paid=False,
        pending_temp_id=pending_join.temp_id,
    )
    session.add(participant)
    print(f"[DEBUG] Participant added for user_id={user_info.id}, group_id={group.id}")

    # 6️⃣ Increment participants
    print("[DEBUG] Step 6: Incrementing group participants count...")
    group.current_participants += 1
    print(
        f"[DEBUG] Updated participant count: {group.current_participants}/{group.max_participants}"
    )

    if group.current_participants >= group.max_participants:
        print(
            "[DEBUG] Group is now full. Updating status to FINALISED and creating delivery order."
        )
        group.status = GroupStatus.FINALISED

        try:
            # 🧠 FIX: Explicitly query participants in async-safe way
            print(
                "[DEBUG] Fetching all participants asynchronously (avoid lazy load)..."
            )
            participant_query = await session.execute(
                select(Participant).where(Participant.group_id == group.id)
            )
            participants = participant_query.scalars().all()
            print(f"[DEBUG] Retrieved {len(participants)} participants from DB.")

            participants_data = []
            for p in participants:
                u_info = get_user_by_id(p.user_id)
                addr = get_user_address(u_info.id)
                participants_data.append(
                    {
                        "user_id": u_info.id,
                        "user_email": u_info.email,
                        "address": {
                            "line1": addr.street,
                            "city": addr.city,
                            "state": addr.state,
                            "country": addr.country,
                            "post_code": addr.postal_code,
                        },
                        "quantity_held": p.quantity_held,
                    }
                )

            print(
                f"[DEBUG] Sending delivery order for {len(participants_data)} participants..."
            )
            await create_delivery_order(
                groupbuy_id=group.id,
                current_participants=group.current_participants,
                product_id=group.product_id,
                product_name=group.product_name,
                participants=participants_data,
            )
            print("[DEBUG] Delivery order created successfully.")
        except RpcError as e:
            print(
                f"[DeliveryService][ERROR] Error creating delivery order: {e.details()}"
            )

        try:
            success, message = update_group_buy_id(
                old_group_buy_id=pending_join.temp_id,
                new_group_buy_id=group.id,
            )
            print(
                f"🧩 PaymentService update_group_buy_id() → success={success}, message={message}"
            )
            if not success:
                print(f"⚠️ [WARN] PaymentService mapping failed: {message}")
        except RpcError as rpc_e:
            print(
                f"❌ [ERROR] gRPC RpcError during update_group_buy_id(): code={rpc_e.code()}, details={rpc_e.details()}"
            )
            raise
        except Exception as e:
            print(f"❌ [ERROR] General Exception during update_group_buy_id(): {e}")
            raise

    # 7️⃣ Clean up
    print("[DEBUG] Step 7: Cleaning up PendingJoinGroup and committing changes...")
    await session.delete(pending_join)
    await session.commit()
    print("[DEBUG] Commit complete. Group join logic finished successfully.")
    print(f"[DEBUG] Returning group_id={group.id}")
    print(f"[DEBUG] =============================\n")

    return group.id
