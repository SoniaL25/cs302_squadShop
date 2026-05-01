import grpc
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from app.grpc_clients import delivery_client
from app.proto import delivery_pb2


@pytest.fixture
def mock_stub():
    """
    Proper fixture to mock gRPC async stub for DeliveryService.
    """
    with patch(
        "app.grpc_clients.delivery_client.grpc.aio.insecure_channel"
    ) as mock_channel:
        # Mock async context manager
        mock_channel_cm = AsyncMock()
        mock_channel.return_value = mock_channel_cm
        mock_channel_cm.__aenter__.return_value = mock_channel_cm
        mock_channel_cm.__aexit__.return_value = None

        # Patch DeliveryServiceStub
        with patch(
            "app.grpc_clients.delivery_client.delivery_pb2_grpc.DeliveryServiceStub"
        ) as mock_stub_cls:
            stub_instance = AsyncMock()
            mock_stub_cls.return_value = stub_instance
            yield stub_instance


# ---------------------------------------------------------------------
# 1. Successful Delivery Order Creation
# ---------------------------------------------------------------------
@pytest.mark.asyncio
async def test_create_delivery_order_success(mock_stub):
    mock_stub.CreateDeliveryOrder.return_value = MagicMock(
        success=True, message="Delivery created", delivery_id="DEL123"
    )

    participants = [
        {
            "user_id": 1,
            "user_email": "user@test.com",
            "address": {
                "line1": "123 Orchard Rd",
                "city": "Singapore",
                "state": "SG",
                "country": "SG",
                "post_code": "123456",
            },
            "quantity_held": 2,
        }
    ]

    ok, msg, delivery_id = await delivery_client.create_delivery_order(
        groupbuy_id=99,
        current_participants=5,
        product_id=42,
        product_name="Snack Box",
        participants=participants,
    )

    assert ok is True
    assert "Delivery created" in msg
    assert delivery_id == "DEL123"
    mock_stub.CreateDeliveryOrder.assert_awaited_once()


# ---------------------------------------------------------------------
# 2. gRPC Failure Case
# ---------------------------------------------------------------------
@pytest.mark.asyncio
async def test_create_delivery_order_failure(mock_stub, capsys):
    err = grpc.RpcError()
    err.details = lambda: "Service down"
    mock_stub.CreateDeliveryOrder.side_effect = err

    participants = [
        {
            "user_id": 1,
            "user_email": "user@test.com",
            "address": {
                "line1": "Blk 123",
                "city": "Singapore",
                "state": "SG",
                "country": "SG",
                "post_code": "54321",
            },
            "quantity_held": 1,
        }
    ]

    ok, msg, delivery_id = await delivery_client.create_delivery_order(
        groupbuy_id=50,
        current_participants=3,
        product_id=11,
        product_name="Sample Product",
        participants=participants,
    )

    assert ok is False
    assert "DeliveryService error" in msg
    assert delivery_id is None

    captured = capsys.readouterr()
    assert "Failed to call DeliveryService" in captured.out


# ---------------------------------------------------------------------
# 3. Validate Request Construction
# ---------------------------------------------------------------------
@pytest.mark.asyncio
async def test_create_delivery_order_request_fields(mock_stub):
    mock_stub.CreateDeliveryOrder.return_value = MagicMock(
        success=True, message="Created", delivery_id="D123"
    )

    participants = [
        {
            "user_id": 77,
            "user_email": "person@example.com",
            "address": {
                "line1": "789 Street",
                "city": "SG",
                "state": "SG",
                "country": "SG",
                "post_code": "654321",
            },
            "quantity_held": 3,
        }
    ]

    await delivery_client.create_delivery_order(
        groupbuy_id=123,
        current_participants=2,
        product_id=456,
        product_name="Keyboard",
        participants=participants,
    )

    # Verify the stub was called with a proper protobuf object
    called_args, _ = mock_stub.CreateDeliveryOrder.call_args
    req = called_args[0]
    assert isinstance(req, delivery_pb2.DeliveryOrderRequest)
    assert req.groupbuy_id == 123
    assert req.current_participants == 2
    assert req.product_name == "Keyboard"
    assert req.participants[0].user_id == 77
    assert req.participants[0].address.city == "SG"
