import pytest
from datetime import datetime, timezone, timedelta

from app.events import (
    _counts,
    start_pending_window_if_all_delivered,
    apply_majority_confirm_if_any,
    apply_majority_fail_if_any,
    finalize_at_deadline,
)


# lightweight stand-ins so we DON'T import app.models (which drags in the DB engine)
class DeliveryStatus:
    CREATED = "created"
    PENDING_WINDOW = "pending_window"
    SUCCESS = "success"
    FAILED = "failed"
    AUTO_CONFIRMED = "auto_confirmed"


class RecipientDeliveryStatus:
    ASSIGNED = "assigned"
    DELIVERED = "delivered"


class RecipientConfirmStatus:
    PENDING = "pending"
    CONFIRM = "confirm"
    FAIL = "fail"
    AUTO_CONFIRM = "auto_confirm"
    AUTO_FAIL = "auto_fail"


class DummyRecipient:
    def __init__(self, delivery_status, confirm_status, user_id=0):
        self.delivery_status = delivery_status
        self.confirm_status = confirm_status
        self.decided_at = None
        self.delivered_at = None
        self.user_id = user_id

class DummyDelivery:
    def __init__(self, status, recips, groupbuy_id="123"):
        self.status = status
        self.recipients = recips
        self.confirm_deadline = None
        self.confirmed_at = None
        self.failed_at = None
        self.groupbuy_id = groupbuy_id


class DummySession:
    async def commit(self):
        return


@pytest.mark.asyncio
async def test_counts_basic(monkeypatch):
    # avoid hitting gRPC in events.py
    async def fake_notify(groupbuy_id: int, refund: bool, reason: str):
        return

    monkeypatch.setattr("app.events.notify_groupbuy_status", fake_notify)

    d = DummyDelivery(
        status=DeliveryStatus.CREATED,
        recips=[
            DummyRecipient(
                RecipientDeliveryStatus.DELIVERED, RecipientConfirmStatus.CONFIRM
            ),
            DummyRecipient(
                RecipientDeliveryStatus.DELIVERED, RecipientConfirmStatus.FAIL
            ),
            DummyRecipient(RecipientDeliveryStatus.DELIVERED, None),
        ],
    )

    total, delivered, confirms, fails, undecided = _counts(d)

    assert total == 3
    assert delivered == 3
    assert confirms == 1
    assert fails == 1
    assert undecided == 1


@pytest.mark.asyncio
async def test_pending_window_all_delivered(monkeypatch):
    async def fake_notify(groupbuy_id: int, refund: bool, reason: str):
        return

    monkeypatch.setattr("app.events.notify_groupbuy_status", fake_notify)

    d = DummyDelivery(
        status=DeliveryStatus.CREATED,
        recips=[
            DummyRecipient(RecipientDeliveryStatus.DELIVERED, None),
            DummyRecipient(RecipientDeliveryStatus.DELIVERED, None),
        ],
    )

    changed = await start_pending_window_if_all_delivered(DummySession(), d)

    assert changed is True
    assert d.status == DeliveryStatus.PENDING_WINDOW
    assert d.confirm_deadline is not None


@pytest.mark.asyncio
async def test_majority_confirm(monkeypatch):
    async def fake_notify(groupbuy_id: int, refund: bool, reason: str):
        return

    monkeypatch.setattr("app.events.notify_groupbuy_status", fake_notify)

    d = DummyDelivery(
        status=DeliveryStatus.PENDING_WINDOW,
        recips=[
            DummyRecipient(
                RecipientDeliveryStatus.DELIVERED,
                RecipientConfirmStatus.CONFIRM,
                user_id=1,
            ),
            DummyRecipient(
                RecipientDeliveryStatus.DELIVERED,
                RecipientConfirmStatus.CONFIRM,
                user_id=2,
            ),
            DummyRecipient(
                RecipientDeliveryStatus.DELIVERED,
                RecipientConfirmStatus.PENDING,
                user_id=3,
            ),
        ],
    )
    d.confirm_deadline = datetime.now(timezone.utc) + timedelta(days=3)
    d.confirmed_at = None

    changed = await apply_majority_confirm_if_any(DummySession(), d)

    assert changed is True
    assert d.status == DeliveryStatus.SUCCESS
    assert d.confirmed_at is not None
    # undecided one should have become AUTO_CONFIRM
    assert any(
        r.confirm_status == RecipientConfirmStatus.AUTO_CONFIRM for r in d.recipients
    )


@pytest.mark.asyncio
async def test_majority_fail(monkeypatch):
    async def fake_notify(groupbuy_id: int, refund: bool, reason: str):
        return

    monkeypatch.setattr("app.events.notify_groupbuy_status", fake_notify)

    d = DummyDelivery(
        status=DeliveryStatus.PENDING_WINDOW,
        recips=[
            DummyRecipient(
                RecipientDeliveryStatus.DELIVERED,
                RecipientConfirmStatus.FAIL,
                user_id=1,
            ),
            DummyRecipient(
                RecipientDeliveryStatus.DELIVERED,
                RecipientConfirmStatus.FAIL,
                user_id=2,
            ),
            DummyRecipient(
                RecipientDeliveryStatus.DELIVERED,
                RecipientConfirmStatus.PENDING,
                user_id=3,
            ),
        ],
    )
    d.confirm_deadline = datetime.now(timezone.utc) + timedelta(days=3)
    d.failed_at = None

    changed = await apply_majority_fail_if_any(DummySession(), d)

    assert changed is True
    assert d.status == DeliveryStatus.FAILED
    assert d.failed_at is not None
    # undecided one should have become AUTO_FAIL
    assert any(
        r.confirm_status == RecipientConfirmStatus.AUTO_FAIL for r in d.recipients
    )


@pytest.mark.asyncio
async def test_finalize_at_deadline_success(monkeypatch):
    async def fake_notify(groupbuy_id: int, refund: bool, reason: str):
        return

    monkeypatch.setattr("app.events.notify_groupbuy_status", fake_notify)

    d = DummyDelivery(
        status=DeliveryStatus.PENDING_WINDOW,
        recips=[
            DummyRecipient(
                RecipientDeliveryStatus.DELIVERED, RecipientConfirmStatus.CONFIRM
            ),
            DummyRecipient(
                RecipientDeliveryStatus.DELIVERED, RecipientConfirmStatus.PENDING
            ),
        ],
    )
    # deadline already passed
    d.confirm_deadline = datetime.now(timezone.utc) - timedelta(days=1)
    d.confirmed_at = None

    changed = await finalize_at_deadline(DummySession(), d)

    assert changed is True
    assert d.status == DeliveryStatus.SUCCESS
    assert d.confirmed_at is not None
    # undecided one should have become AUTO_CONFIRM
    assert any(
        r.confirm_status == RecipientConfirmStatus.AUTO_CONFIRM for r in d.recipients
    )
