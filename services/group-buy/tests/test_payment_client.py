import grpc
import pytest
from unittest.mock import patch, MagicMock
from app.grpc_clients import payment_client
from app.proto import payment_pb2


@pytest.fixture
def mock_stub():
    """Fixture to mock gRPC stub for PaymentApiService."""
    with patch("app.grpc_clients.payment_client.get_payment_stub") as mock_get_stub:
        stub = MagicMock()
        mock_get_stub.return_value = stub
        yield stub


# ----------------------------------------------------------------------
# 1. Health Check
# ----------------------------------------------------------------------
def test_check_payment_health_success(mock_stub):
    mock_stub.HealthCheck.return_value = payment_pb2.HealthStatusResponse(
        status=200, message="OK"
    )

    ok, msg = payment_client.check_payment_health()
    assert ok is True
    assert msg == "OK"
    mock_stub.HealthCheck.assert_called_once()


def test_check_payment_health_failure(mock_stub, capsys):
    err = grpc.RpcError()
    err.details = lambda: "Connection refused"
    mock_stub.HealthCheck.side_effect = err

    ok, msg = payment_client.check_payment_health()
    assert ok is False
    assert "unavailable" in msg.lower()

    captured = capsys.readouterr()
    assert "PaymentClient" in captured.out


# ----------------------------------------------------------------------
# 2. Get Payment Link
# ----------------------------------------------------------------------
def test_get_payment_link_success(mock_stub):
    mock_stub.GetPaymentLink.return_value = payment_pb2.PaymentLinkResponse(
        success=True,
        message="Link generated",
        payment_link="https://escrow.example/link/123",
    )

    ok, msg, link = payment_client.get_payment_link(
        buyer_email="buyer@test.com",
        seller_email="seller@test.com",
        group_buy_id=42,
        total_price=99.9,
        item_title="Fancy Item",
        address={
            "line1": "123 Street",
            "city": "Singapore",
            "state": "SG",
            "country": "SG",
            "post_code": "123456",
        },
    )

    assert ok is True
    assert "Link generated" in msg
    assert link.startswith("https://")
    mock_stub.GetPaymentLink.assert_called_once()


def test_get_payment_link_failure(mock_stub):
    err = grpc.RpcError()
    err.details = lambda: "Payment service down"
    mock_stub.GetPaymentLink.side_effect = err

    ok, msg, link = payment_client.get_payment_link(
        "buyer@test.com",
        "seller@test.com",
        1,
        20.0,
        "Product",
        {
            "line1": "1 St",
            "city": "SG",
            "state": "SG",
            "country": "SG",
            "post_code": "100000",
        },
    )
    assert ok is False
    assert "gRPC Error" in msg
    assert link is None


# ----------------------------------------------------------------------
# 3. Refund Payment
# ----------------------------------------------------------------------
def test_refund_payment_success(mock_stub):
    mock_stub.RefundPayment.return_value = payment_pb2.RefundStatusResponse(
        success=True, message="Refund successful"
    )

    ok, msg = payment_client.refund_payment(["buyer1@test.com"], 100)
    assert ok is True
    assert "Refund successful" in msg
    mock_stub.RefundPayment.assert_called_once()


def test_refund_payment_failure(mock_stub):
    err = grpc.RpcError()
    err.details = lambda: "Refund error"
    mock_stub.RefundPayment.side_effect = err

    ok, msg = payment_client.refund_payment(["buyer2@test.com"], 101)
    assert ok is False
    assert "gRPC Error" in msg


# ----------------------------------------------------------------------
# 4. Update GroupBuy ID
# ----------------------------------------------------------------------
def test_update_group_buy_id_success(mock_stub):
    mock_stub.UpdateGroupBuyId.return_value = payment_pb2.UpdateGroupBuyIdResponse(
        success=True, message="Updated successfully"
    )

    ok, msg = payment_client.update_group_buy_id(10, 20)
    assert ok is True
    assert msg == "Updated successfully"
    mock_stub.UpdateGroupBuyId.assert_called_once()


def test_update_group_buy_id_failure(mock_stub):
    err = grpc.RpcError()
    err.details = lambda: "Failed to update"
    mock_stub.UpdateGroupBuyId.side_effect = err

    ok, msg = payment_client.update_group_buy_id(5, 6)
    assert ok is False
    assert "gRPC Error" in msg


# ----------------------------------------------------------------------
# 5. Release Payment
# ----------------------------------------------------------------------
def test_release_payment_success(mock_stub, capsys):
    mock_stub.ReleasePayment.return_value = payment_pb2.ReleasePaymentResponse(
        success=True, message="Payment released"
    )

    ok, msg = payment_client.release_payment(99)
    assert ok is True
    assert "Payment released" in msg

    captured = capsys.readouterr()
    assert "ReleasePayment" in captured.out


def test_release_payment_failure(mock_stub):
    err = grpc.RpcError()
    err.details = lambda: "Network error"
    mock_stub.ReleasePayment.side_effect = err

    ok, msg = payment_client.release_payment(99)
    assert ok is False
    assert "gRPC Error" in msg
