import asyncio
from datetime import datetime, timezone
from sqlalchemy import select
from app.db import get_session
from app.grpc_clients.user_client import get_user_by_id
from app.models import Group, GroupStatus, Participant
from app.grpc_clients.payment_client import refund_payment
from app.grpc_clients.catalog_client import release_stock

CHECK_INTERVAL = 300  # seconds (5 minutes)


async def schedule_group_expiry_checker():
    """Runs periodically to check and handle expired, unfinalized groups."""
    while True:
        try:
            # use async-for since get_session() is an async generator
            async for session in get_session():
                now = datetime.now(timezone.utc)

                # Find groups past expiry that are still OPEN
                result = await session.execute(
                    select(Group).where(
                        Group.status == GroupStatus.OPEN, Group.expiry_time < now
                    )
                )
                expired_groups = result.scalars().all()

                for group in expired_groups:
                    print(f"[Timer] Expiring group {group.id}")
                    await handle_group_expiry(session, group)

                await session.commit()
                await session.close()

        except Exception as e:
            print(f"[Timer] Error during expiry check: {e}")

        await asyncio.sleep(CHECK_INTERVAL)


async def handle_group_expiry(session, group):
    """Cancel and refund an expired group using a single gRPC refund request."""
    group.status = GroupStatus.CANCELLED

    # Get all participants in this group
    result = await session.execute(
        select(Participant).where(Participant.group_id == group.id)
    )
    participants = result.scalars().all()

    if not participants:
        print(f"[Timer] No participants found for group {group.id}")
        return

    # Collect buyer emails for bulk refund
    buyer_emails = []
    for p in participants:
        try:
            # Fetch user email using gRPC (assuming it's not stored in Participant)
            user = get_user_by_id(p.user_id)
            buyer_emails.append(user.email)
        except Exception as e:
            print(f"[Timer] Failed to fetch email for user {p.user_id}: {e}")

    if not buyer_emails:
        print(f"[Timer] No valid emails for group {group.id}, skipping refund")
        return

    # Perform a single refund request for all participants
    try:
        success, message = refund_payment(
            buyer_email_list=buyer_emails, group_buy_id=group.id, trans_type="DEPOSIT"
        )

        if success:
            print(
                f"[Refund] Refund request accepted by PaymentService for group {group.id}: {message}"
            )

            # Release all held stock once
            total_qty = sum(p.quantity_held for p in participants)
            release_stock(str(group.product_id), total_qty)

            # Update participants' deposit status
            for p in participants:
                p.deposit_paid = False
        else:
            print(f"[Refund] Refund request failed for group {group.id}: {message}")

    except Exception as e:
        print(f"[Refund] Error calling RefundPayment for group {group.id}: {e}")

    await session.commit()
