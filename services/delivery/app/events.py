# app/events.py
import os
from datetime import datetime, timezone, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import (
    Delivery,
    DeliveryStatus,
    Recipient,
    RecipientDeliveryStatus,
    RecipientConfirmStatus,
)
from app.grpc_client import notify_groupbuy_status  # ✅ import actual gRPC call


# --------------------------------------------------------------------------- #
#                            🔔 NOTIFY HELPERS                                 #
# --------------------------------------------------------------------------- #
async def notify_groupbuy_update(groupbuy_id: int, status: str, reason: str = ""):
    """Local status notifier (logs only)."""
    print(
        f"📣 [notify_groupbuy_update] groupbuy={groupbuy_id} → status={status} | reason='{reason}'"
    )


# --------------------------------------------------------------------------- #
#                                 ⏰ UTILITIES                                 #
# --------------------------------------------------------------------------- #
def _as_aware_utc(dt):
    if dt is None:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def _counts(delivery: Delivery):
    recs = delivery.recipients
    total = len(recs)
    delivered = sum(
        r.delivery_status == RecipientDeliveryStatus.DELIVERED for r in recs
    )
    confirms = sum(
        r.confirm_status
        in (RecipientConfirmStatus.CONFIRM, RecipientConfirmStatus.AUTO_CONFIRM)
        for r in recs
    )
    fails = sum(
        r.confirm_status
        in (RecipientConfirmStatus.FAIL, RecipientConfirmStatus.AUTO_FAIL)
        for r in recs
    )
    undecided = sum(
        r.confirm_status is None or r.confirm_status == RecipientConfirmStatus.PENDING
        for r in recs
    )
    print(
        f"🧾 [_counts] total={total}, delivered={delivered}, confirms={confirms}, fails={fails}, undecided={undecided}"
    )
    return total, delivered, confirms, fails, undecided


AUTO_DELIVER_ON_CREATE = os.getenv("AUTO_DELIVER_ON_CREATE", "true").lower() == "true"
CONFIRM_WINDOW_SEC = int(os.getenv("CONFIRM_WINDOW", "604800"))


# --------------------------------------------------------------------------- #
#                       🚚 AUTO DELIVERY HANDLING LOGIC                        #
# --------------------------------------------------------------------------- #
async def auto_deliver_all_recipients(session: AsyncSession, delivery: Delivery) -> int:
    print(
        f"\n🚀 [auto_deliver_all_recipients] Starting auto-delivery for groupbuy_id={delivery.groupbuy_id}"
    )
    now = datetime.now(timezone.utc)
    updated = 0

    for r in delivery.recipients:
        if r.delivery_status == RecipientDeliveryStatus.ASSIGNED:
            print(f"📦 Delivering → user_id={r.user_id}, qty={r.quantity}")
            r.delivery_status = RecipientDeliveryStatus.DELIVERED
            r.confirm_status = RecipientConfirmStatus.PENDING
            r.delivered_at = now
            updated += 1

    if updated:
        print(
            f"✅ [auto_deliver_all_recipients] {updated} recipients marked DELIVERED at {now.isoformat()}"
        )
    else:
        print(
            "⚠️  [auto_deliver_all_recipients] No ASSIGNED recipients found — skipping."
        )

    if updated and delivery.status not in (
        DeliveryStatus.SUCCESS,
        DeliveryStatus.FAILED,
    ):
        delivery.status = DeliveryStatus.PENDING_WINDOW
        delivery.confirm_deadline = now + timedelta(seconds=CONFIRM_WINDOW_SEC)
        print(
            f"🕒 [auto_deliver_all_recipients] Delivery moved to PENDING_WINDOW | deadline={delivery.confirm_deadline.isoformat()}"
        )

    await session.commit()
    print(
        f"💾 [auto_deliver_all_recipients] DB commit complete for groupbuy_id={delivery.groupbuy_id}\n"
    )
    return updated


# --------------------------------------------------------------------------- #
#                      🕒 START PENDING WINDOW LOGIC                           #
# --------------------------------------------------------------------------- #
async def start_pending_window_if_all_delivered(
    session: AsyncSession, delivery: Delivery
) -> bool:
    print(
        f"\n🕵️‍♂️ [start_pending_window_if_all_delivered] Checking delivery {delivery.groupbuy_id}"
    )
    total, delivered, _, _, _ = _counts(delivery)

    if (
        total > 0
        and delivered == total
        and delivery.status
        not in (
            DeliveryStatus.PENDING_WINDOW,
            DeliveryStatus.SUCCESS,
            DeliveryStatus.FAILED,
        )
    ):
        now = datetime.now(timezone.utc)
        delivery.status = DeliveryStatus.PENDING_WINDOW
        delivery.confirm_deadline = now + timedelta(days=7)
        print(
            f"✅ [start_pending_window_if_all_delivered] All {delivered}/{total} delivered. 7-day confirm window started."
        )
        await notify_groupbuy_update(
            delivery.groupbuy_id,
            "PENDING_WINDOW",
            "All recipients delivered; 7-day window started",
        )
        await session.commit()
        return True

    print("⏳ [start_pending_window_if_all_delivered] Conditions not met yet.")
    return False


# --------------------------------------------------------------------------- #
#                        ✅ MAJORITY CONFIRM HANDLING                          #
# --------------------------------------------------------------------------- #
async def apply_majority_confirm_if_any(
    session: AsyncSession, delivery: Delivery
) -> bool:
    print(
        f"\n📊 [apply_majority_confirm_if_any] Evaluating majority confirm for {delivery.groupbuy_id}"
    )
    if (
        delivery.status != DeliveryStatus.PENDING_WINDOW
        or not delivery.confirm_deadline
    ):
        print(
            "⚠️  [apply_majority_confirm_if_any] Not in PENDING_WINDOW or no deadline — skipping."
        )
        return False

    now = datetime.now(timezone.utc)
    deadline = _as_aware_utc(delivery.confirm_deadline)
    if deadline is None or now >= deadline:
        print("⏰ [apply_majority_confirm_if_any] Deadline expired — skipping.")
        return False

    total, _, confirms, _, _ = _counts(delivery)
    if confirms * 2 > total:
        print(
            f"🎉 [apply_majority_confirm_if_any] Majority confirmed ({confirms}/{total}) → SUCCESS."
        )
        delivery.status = DeliveryStatus.SUCCESS
        delivery.confirmed_at = now

        for r in delivery.recipients:
            if r.confirm_status in (None, RecipientConfirmStatus.PENDING):
                r.confirm_status = RecipientConfirmStatus.AUTO_CONFIRM
                r.decided_at = now
                print(f"🟢 AUTO-CONFIRM → user_id={r.user_id}")

        await notify_groupbuy_update(
            delivery.groupbuy_id,
            "SUCCESS",
            "Majority confirmed; auto-confirmed remaining.",
        )
        await session.commit()
        await notify_groupbuy_status(
            int(delivery.groupbuy_id),
            refund=False,
            reason="Majority confirmed before deadline",
        )
        print(
            f"✅ [apply_majority_confirm_if_any] GroupBuy {delivery.groupbuy_id} marked SUCCESS.\n"
        )
        return True

    print(f"⏳ [apply_majority_confirm_if_any] No majority yet ({confirms}/{total}).")
    return False


# --------------------------------------------------------------------------- #
#                        ❌ MAJORITY FAIL HANDLING                             #
# --------------------------------------------------------------------------- #
async def apply_majority_fail_if_any(session: AsyncSession, delivery: Delivery) -> bool:
    print(
        f"\n📊 [apply_majority_fail_if_any] Evaluating majority FAIL for {delivery.groupbuy_id}"
    )
    if (
        delivery.status != DeliveryStatus.PENDING_WINDOW
        or not delivery.confirm_deadline
    ):
        print(
            "⚠️  [apply_majority_fail_if_any] Not in PENDING_WINDOW or no deadline — skipping."
        )
        return False

    now = datetime.now(timezone.utc)
    deadline = _as_aware_utc(delivery.confirm_deadline)
    if deadline is None or now >= deadline:
        print("⏰ [apply_majority_fail_if_any] Deadline expired — skipping.")
        return False

    total, _, _, fails, _ = _counts(delivery)
    if fails * 2 > total:
        print(
            f"💀 [apply_majority_fail_if_any] Majority failed ({fails}/{total}) → FAILED."
        )
        delivery.status = DeliveryStatus.FAILED
        delivery.failed_at = now

        for r in delivery.recipients:
            if r.confirm_status in (None, RecipientConfirmStatus.PENDING):
                r.confirm_status = RecipientConfirmStatus.AUTO_FAIL
                r.decided_at = now
                print(f"🔴 AUTO-FAIL → user_id={r.user_id}")

        await notify_groupbuy_update(
            delivery.groupbuy_id, "FAILED", "Majority failed; auto-failed remaining."
        )
        await session.commit()
        await notify_groupbuy_status(
            int(delivery.groupbuy_id),
            refund=True,
            reason="Majority failed before deadline",
        )
        print(
            f"❌ [apply_majority_fail_if_any] GroupBuy {delivery.groupbuy_id} marked FAILED.\n"
        )
        return True

    print(f"⏳ [apply_majority_fail_if_any] No fail majority yet ({fails}/{total}).")
    return False


# --------------------------------------------------------------------------- #
#                         🕛 FINAL DEADLINE HANDLING                           #
# --------------------------------------------------------------------------- #
async def finalize_at_deadline(session: AsyncSession, delivery: Delivery) -> bool:
    print(
        f"\n⏰ [finalize_at_deadline] Checking deadline for delivery {delivery.groupbuy_id}"
    )
    if (
        delivery.status != DeliveryStatus.PENDING_WINDOW
        or not delivery.confirm_deadline
    ):
        print(
            "⚠️  [finalize_at_deadline] Not in PENDING_WINDOW or no deadline — skipping."
        )
        return False

    now = datetime.now(timezone.utc)
    deadline = _as_aware_utc(delivery.confirm_deadline)
    if deadline is None or now < deadline:
        print("⏳ [finalize_at_deadline] Still before deadline — skipping.")
        return False

    total, _, confirms, fails, undecided = _counts(delivery)
    print(
        f"🧮 [finalize_at_deadline] confirms={confirms}, fails={fails}, undecided={undecided}"
    )

    if fails * 2 > total:
        print("💀 [finalize_at_deadline] Majority failed at deadline → FAILED.")
        delivery.status = DeliveryStatus.FAILED
        delivery.failed_at = now
        for r in delivery.recipients:
            if r.confirm_status in (None, RecipientConfirmStatus.PENDING):
                r.confirm_status = RecipientConfirmStatus.AUTO_FAIL
                r.decided_at = now
        await session.commit()
        await notify_groupbuy_update(
            delivery.groupbuy_id, "FAILED", "Majority failed at deadline"
        )
        await notify_groupbuy_status(
            int(delivery.groupbuy_id), refund=True, reason="Majority failed at deadline"
        )
        return True

    print("🏁 [finalize_at_deadline] Confirming all undecided → SUCCESS.")
    for r in delivery.recipients:
        if r.confirm_status in (None, RecipientConfirmStatus.PENDING):
            r.confirm_status = RecipientConfirmStatus.AUTO_CONFIRM
            r.decided_at = now

    delivery.status = DeliveryStatus.SUCCESS
    delivery.confirmed_at = now
    await session.commit()
    await notify_groupbuy_update(
        delivery.groupbuy_id, "SUCCESS", "Auto-confirmed at deadline"
    )
    await notify_groupbuy_status(
        int(delivery.groupbuy_id), refund=False, reason="Auto-confirmed at deadline"
    )
    print(
        f"✅ [finalize_at_deadline] Delivery {delivery.groupbuy_id} finalized as SUCCESS.\n"
    )
    return True
