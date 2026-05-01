import pytest
import grpc
from unittest.mock import AsyncMock, patch, MagicMock
from app.grpc_server.groupbuy_server import GroupBuyCallbackServiceServicer
from app.proto import groupbuy_pb2


def setup_mock_session(mock_session, participants=None, group=None):
    mock_execute_result = MagicMock()
    mock_scalars = MagicMock()
    mock_scalars.all.return_value = participants or []
    mock_execute_result.scalars.return_value = mock_scalars

    mock_session_instance = AsyncMock()
    mock_session_instance.execute.return_value = mock_execute_result
    mock_session_instance.get.return_value = group
    mock_session.return_value = mock_session_instance
    return mock_session_instance


@pytest.mark.asyncio
@patch("app.grpc_server.groupbuy_server.get_session", new_callable=AsyncMock)
@patch("app.grpc_server.groupbuy_server.get_user_by_id")
@patch("app.grpc_server.groupbuy_server.refund_payment")
@patch("app.grpc_server.groupbuy_server.release_stock")
async def test_delivery_status_refund_true(
    mock_release, mock_refund, mock_get_user, mock_session
):
    mock_group = MagicMock(id=1, product_id="A123")
    mock_participant = MagicMock(user_id=1, quantity_held=2)
    setup_mock_session(mock_session, participants=[mock_participant], group=mock_group)
    mock_get_user.return_value.email = "buyer@test.com"
    mock_refund.return_value = (True, "ok")

    service = GroupBuyCallbackServiceServicer()
    req = groupbuy_pb2.DeliveryStatusRequest(groupbuy_id=1, refund=True)
    context = MagicMock()

    resp = await service.DeliveryStatusCallback(req, context)
    mock_refund.assert_called_once()
    mock_release.assert_called_once_with("A123", 2)
    assert resp.success


@pytest.mark.asyncio
@patch("app.grpc_server.groupbuy_server.get_session", new_callable=AsyncMock)
@patch("app.grpc_server.groupbuy_server.get_user_by_id")
@patch("app.grpc_server.groupbuy_server.get_user_address")
@patch("app.grpc_server.groupbuy_server.get_payment_link")
async def test_delivery_status_full_payment_false(
    mock_link, mock_addr, mock_user, mock_session
):
    mock_group = MagicMock(
        id=1, seller_email="seller@test.com", product_name="Snack Box", product_id="X1"
    )
    mock_participant = MagicMock(user_id=2, quantity_held=1)
    setup_mock_session(mock_session, participants=[mock_participant], group=mock_group)

    mock_user.return_value = MagicMock(id=2, email="buyer@test.com")
    mock_addr.return_value = MagicMock(
        street="Main", city="SG", state="SG", country="SG", postal_code="123"
    )
    mock_link.return_value = (True, "msg", "paylink.com")

    service = GroupBuyCallbackServiceServicer()
    req = groupbuy_pb2.DeliveryStatusRequest(groupbuy_id=1, refund=False)
    context = MagicMock()
    resp = await service.DeliveryStatusCallback(req, context)

    mock_link.assert_called_once()
    assert resp.success


@pytest.mark.asyncio
@patch(
    "app.grpc_server.groupbuy_server.process_payment_callback_logic",
    new_callable=AsyncMock,
)
@patch("app.grpc_server.groupbuy_server.get_session", new_callable=AsyncMock)
async def test_payment_callback_deposit_paid_creates_group(mock_session, mock_logic):
    pending_group = MagicMock(temp_id=11)
    # simulate async SQLAlchemy scalar_one_or_none
    mock_execute_result = MagicMock()
    mock_execute_result.scalar_one_or_none.return_value = pending_group
    mock_session_instance = AsyncMock()
    mock_session_instance.execute.return_value = mock_execute_result
    mock_session.return_value = mock_session_instance

    service = GroupBuyCallbackServiceServicer()
    req = groupbuy_pb2.PaymentCallbackRequest(
        buyer_email="buyer@test.com",
        group_buy_id=11,
        payment_status="DEPOSIT_PAID",
    )
    context = MagicMock()

    resp = await service.PaymentCallback(req, context)
    mock_logic.assert_awaited_once()
    assert resp.success
    assert "Processed DEPOSIT_PAID" in resp.message


@pytest.mark.asyncio
@patch("app.grpc_server.groupbuy_server.get_session", new_callable=AsyncMock)
@patch("app.grpc_server.groupbuy_server.get_user_by_id")
@patch("app.grpc_server.groupbuy_server.release_stock")
async def test_payment_callback_deposit_refunded_removes_participant(
    mock_release, mock_user, mock_session
):
    mock_participant = MagicMock(
        user_id=1, quantity_held=1, group=MagicMock(product_id="A123")
    )
    mock_user.return_value.email = "buyer@test.com"
    setup_mock_session(mock_session, participants=[mock_participant])

    service = GroupBuyCallbackServiceServicer()
    req = groupbuy_pb2.PaymentCallbackRequest(
        buyer_email="buyer@test.com",
        group_buy_id=42,
        payment_status="DEPOSIT_REFUNDED",
    )
    context = MagicMock()

    resp = await service.PaymentCallback(req, context)
    mock_release.assert_called_once_with("A123", 1)
    assert resp.success
    assert "Processed DEPOSIT_REFUNDED" in resp.message


@pytest.mark.asyncio
@patch("app.grpc_server.groupbuy_server.release_payment")
@patch("app.grpc_server.groupbuy_server.get_session", new_callable=AsyncMock)
@patch("app.grpc_server.groupbuy_server.get_user_by_id")
async def test_payment_callback_full_paid_triggers_release(
    mock_user, mock_session, mock_release
):
    mock_participant = MagicMock(
        balance_paid=True, user_id=1, group=MagicMock(product_id="A1")
    )
    mock_user.return_value.email = "buyer@test.com"
    # simulate a list with one paid participant
    setup_mock_session(mock_session, participants=[mock_participant])

    mock_release.return_value = (True, "Funds released")

    service = GroupBuyCallbackServiceServicer()
    req = groupbuy_pb2.PaymentCallbackRequest(
        buyer_email="buyer@test.com",
        group_buy_id=55,
        payment_status="FULL_PAID",
    )
    context = MagicMock()

    # Run the callback
    resp = await service.PaymentCallback(req, context)

    # Validate
    assert resp.success, f"Response failed with message: {resp.message}"
    mock_release.assert_called_once()
    assert "Processed FULL_PAID" in resp.message


@pytest.mark.asyncio
async def test_payment_callback_exception_handling():
    service = GroupBuyCallbackServiceServicer()
    req = groupbuy_pb2.PaymentCallbackRequest(
        buyer_email="x@test.com", group_buy_id=99, payment_status="DEPOSIT_PAID"
    )
    context = MagicMock()

    async def raise_db_error():
        raise Exception("DB error")

    with patch("app.grpc_server.groupbuy_server.get_session", new=raise_db_error):
        resp = await service.PaymentCallback(req, context)
        assert not resp.success
        assert "DB error" in resp.message
