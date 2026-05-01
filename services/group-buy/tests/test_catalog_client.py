import pytest
import grpc
from unittest.mock import patch, MagicMock
from app.grpc_clients import catalog_client
from app.proto import catalog_pb2


@pytest.fixture
def mock_stub():
    """Fixture to mock gRPC stub for CatalogService."""
    with patch("app.grpc_clients.catalog_client.get_catalog_stub") as mock_get_stub:
        stub = MagicMock()
        mock_get_stub.return_value = stub
        yield stub


# ---------------------------------------------------------------------
# 1. Get Product Details
# ---------------------------------------------------------------------
def test_get_product_details_success(mock_stub):
    mock_stub.GetProductDetails.return_value = catalog_pb2.ProductResponse(
        productId="P123", name="Test Product", stock=50
    )

    response = catalog_client.get_product_details("P123")

    assert response.name == "Test Product"
    mock_stub.GetProductDetails.assert_called_once()
    args, _ = mock_stub.GetProductDetails.call_args
    assert args[0].productId == "P123"


def test_get_product_details_failure(mock_stub):
    err = grpc.RpcError()
    err.details = lambda: "Internal Error"  # mimic real gRPC exception
    mock_stub.GetProductDetails.side_effect = err

    with pytest.raises(grpc.RpcError):
        catalog_client.get_product_details("P404")


# ---------------------------------------------------------------------
# 2. Reserve Stock
# ---------------------------------------------------------------------
def test_reserve_stock_success(mock_stub, capsys):
    mock_stub.ReserveStock.return_value = catalog_pb2.StockResponse(
        available=True, remainingStock=10
    )

    response = catalog_client.reserve_stock("P123", 5)

    assert response.available
    mock_stub.ReserveStock.assert_called_once()
    args, _ = mock_stub.ReserveStock.call_args
    assert args[0].quantity == 5

    captured = capsys.readouterr()
    assert "Reserved 5 units" in captured.out


def test_reserve_stock_failure(mock_stub):
    error = grpc.RpcError()
    error.details = lambda: "Stock unavailable"
    mock_stub.ReserveStock.side_effect = error

    with pytest.raises(grpc.RpcError):
        catalog_client.reserve_stock("P123", 100)


# ---------------------------------------------------------------------
# 3. Release Stock
# ---------------------------------------------------------------------
def test_release_stock_success(mock_stub, capsys):
    mock_stub.ReleaseStock.return_value = catalog_pb2.StockResponse(
        available=True, remainingStock=30
    )

    success = catalog_client.release_stock("P123", 2)
    assert success is True
    mock_stub.ReleaseStock.assert_called_once()

    captured = capsys.readouterr()
    assert "Released 2 of P123" in captured.out


def test_release_stock_failure(mock_stub):
    mock_stub.ReleaseStock.return_value = catalog_pb2.StockResponse(
        available=False, remainingStock=5
    )

    success = catalog_client.release_stock("P404", 3)
    assert success is False
    mock_stub.ReleaseStock.assert_called_once()


def test_release_stock_rpc_error(mock_stub):
    err = grpc.RpcError()
    err.details = lambda: "gRPC failure"
    mock_stub.ReleaseStock.side_effect = err

    # Should not raise — function catches and returns False
    result = catalog_client.release_stock("X", 1)
    assert result is False


# ---------------------------------------------------------------------
# 4. Check Stock
# ---------------------------------------------------------------------
def test_check_stock_available(mock_stub):
    mock_stub.CheckStock.return_value = catalog_pb2.StockResponse(
        available=True, remainingStock=25
    )

    available, remaining = catalog_client.check_stock("P123", 3)
    assert available is True
    assert remaining == 25


def test_check_stock_rpc_error(mock_stub):
    err = grpc.RpcError()
    err.details = lambda: "Network down"
    mock_stub.CheckStock.side_effect = err

    with pytest.raises(grpc.RpcError):
        catalog_client.check_stock("P123", 5)


# ---------------------------------------------------------------------
# 5. Reduce Stock
# ---------------------------------------------------------------------
def test_reduce_stock_success(mock_stub, capsys):
    mock_stub.ReduceStock.return_value = catalog_pb2.StockResponse(
        available=True, remainingStock=8
    )

    success = catalog_client.reduce_stock("P123", 2)
    assert success is True
    mock_stub.ReduceStock.assert_called_once()

    captured = capsys.readouterr()
    assert "Reduced stock" in captured.out


def test_reduce_stock_failed(mock_stub):
    mock_stub.ReduceStock.return_value = catalog_pb2.StockResponse(
        available=False, remainingStock=1
    )

    success = catalog_client.reduce_stock("P404", 5)
    assert success is False
    mock_stub.ReduceStock.assert_called_once()


def test_reduce_stock_rpc_error(mock_stub):
    err = grpc.RpcError()
    err.details = lambda: "Timeout"
    mock_stub.ReduceStock.side_effect = err

    # Should not raise, returns False
    result = catalog_client.reduce_stock("P123", 3)
    assert result is False
