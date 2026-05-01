from sqlalchemy import select
from datetime import datetime, timedelta, timezone
from grpc import RpcError
from app.grpc_clients.catalog_client import *
from app.grpc_clients.user_client import *
from app.grpc_clients.payment_client import *
from app.models import Group, Participant, GroupStatus, PendingGroup
from app.db import get_session

DEFAULT_SHIPPING_FEE = 20


# Receive response from Payment Service -> proceed to create group
async def process_payment_callback_logic(
    session, buyer_email: str, temp_group_id: int, payment_status: str
) -> int:
    print("🔹 [DEBUG] Entered process_payment_callback_logic()")
    print(
        f"🔹 [DEBUG] buyer_email={buyer_email}, temp_group_id={temp_group_id}, payment_status={payment_status}"
    )

    try:
        # 1️⃣ Retrieve pending group info
        print("🔹 [DEBUG] Querying PendingGroup table ...")
        pending = await session.execute(
            select(PendingGroup).where(PendingGroup.temp_id == temp_group_id)
        )
        pending_group = pending.scalar_one_or_none()
        print(f"🔹 [DEBUG] PendingGroup found? {bool(pending_group)}")

        if not pending_group:
            raise Exception(f"❌ Pending group not found for temp_id={temp_group_id}")

        # 2️⃣ Fetch user info
        print(f"🔹 [DEBUG] Fetching user info for {buyer_email} ...")
        user_info = get_user_by_email(buyer_email)
        if not user_info:
            raise Exception(f"❌ No user_info found for email={buyer_email}")
        print(f"   ✅ user_info.id={user_info.id}, user_info.email={user_info.email}")

        # 3️⃣ Fetch product info
        print(
            f"🔹 [DEBUG] Fetching product info for product_id={pending_group.product_id} ..."
        )
        product = get_product_details(pending_group.product_id)
        if not product:
            raise Exception(
                f"❌ No product found for product_id={pending_group.product_id}"
            )
        print(f"   ✅ product success={product}")
        print(
            f"   ✅ product.id={product.productId}, product.name={product.name}, seller={product.seller_email}"
        )

        # 4️⃣ Create group object
        print("🔹 [DEBUG] Creating Group object ...")
        group = Group(
            product_id=product.productId,
            product_name=product.name,
            product_description=product.description,
            product_price=product.price,
            seller_email=product.seller_email,
            shipping_fee=DEFAULT_SHIPPING_FEE,
            max_participants=pending_group.max_participants,
            current_participants=1,
            pending_group_id=pending_group.temp_id,
            product_remaining=product.stock,
            status=GroupStatus.OPEN,
            start_time=datetime.now(timezone.utc),
            expiry_time=datetime.now(timezone.utc) + timedelta(days=7),
        )
        session.add(group)
        print("   ✅ Group object staged for commit")

        # 🔥 FIRST FLUSH — get assigned group.id
        await session.flush()
        print(f"   ✅ Group flushed to DB with assigned id={group.id}")

        # 5️⃣ Create participant
        print("🔹 [DEBUG] Creating Participant object ...")
        participant = Participant(
            group_id=group.id,
            user_id=user_info.id,
            deposit_paid=True,
            deposit_amount=pending_group.deposit_amount,
            quantity_held=pending_group.product_quantity,
            joined_at=datetime.now(timezone.utc),
            deposit_time=datetime.now(timezone.utc),
            payment_link_deposit=pending_group.payment_link_deposit,
        )
        session.add(participant)
        print("   ✅ Participant staged for commit")

        # 6️⃣ Delete pending record
        print(f"🔹 [DEBUG] Deleting PendingGroup temp_id={pending_group.temp_id} ...")
        await session.delete(pending_group)

        # 7️⃣ Commit everything
        print("🔹 [DEBUG] Committing group & participant creation ...")
        await session.commit()
        print("   ✅ Commit successful")

        # 8️⃣ Notify payment service to map temp → real id
        print(
            f"🔹 [DEBUG] Calling update_group_buy_id() → old={pending_group.temp_id}, new={group.id}"
        )
        try:
            success, message = update_group_buy_id(
                old_group_buy_id=pending_group.temp_id,
                new_group_buy_id=group.id,
            )
            print(
                f"   🧩 PaymentService update_group_buy_id() → success={success}, message={message}"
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

        print(f"✅ [GroupBuy] Group created successfully. group_id={group.id}")
        return group.id

    except Exception as e:
        print(f"❌ [FATAL] process_payment_callback_logic() failed at step: {e}")
        raise
