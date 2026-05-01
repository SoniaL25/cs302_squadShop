import pytest
from unittest.mock import patch, MagicMock
from app.grpc_clients import user_client
from app.proto import user_pb2


@pytest.fixture
def mock_stub():
    """Fixture that mocks the gRPC stub for all tests."""
    with patch("app.grpc_clients.user_client.get_user_stub") as mock_get_stub:
        mock_stub = MagicMock()
        mock_get_stub.return_value = mock_stub
        yield mock_stub


# -------------------------------------------------------------------------
# TEST: Get User by ID
# -------------------------------------------------------------------------
def test_get_user_by_id_success(mock_stub):
    mock_stub.GetUserById.return_value = user_pb2.UserResponse(
        id=1, email="test@example.com", name="John Doe"
    )
    resp = user_client.get_user_by_id(1)
    assert resp.id == 1
    assert resp.email == "test@example.com"
    mock_stub.GetUserById.assert_called_once()


# -------------------------------------------------------------------------
# TEST: Get User by Google ID
# -------------------------------------------------------------------------
def test_get_user_by_google_id(mock_stub):
    mock_stub.GetUserByGoogleId.return_value = user_pb2.UserResponse(
        id=2, email="google@example.com", name="Jane"
    )
    resp = user_client.get_user_by_google_id("google123")
    assert resp.email == "google@example.com"
    mock_stub.GetUserByGoogleId.assert_called_once()


# -------------------------------------------------------------------------
# TEST: Get User by Email
# -------------------------------------------------------------------------
def test_get_user_by_email(mock_stub):
    mock_stub.GetUserByEmail.return_value = user_pb2.UserResponse(
        id=3, email="alpha@example.com", name="Alpha"
    )
    resp = user_client.get_user_by_email("alpha@example.com")
    assert resp.name == "Alpha"
    mock_stub.GetUserByEmail.assert_called_once()


# -------------------------------------------------------------------------
# TEST: Create User
# -------------------------------------------------------------------------
def test_create_user(mock_stub):
    mock_stub.CreateUser.return_value = user_pb2.UserResponse(
        id=4, email="new@example.com", name="New User"
    )
    resp = user_client.create_user(
        "new@example.com", "New User", "pic.png", "google_123"
    )
    assert resp.email == "new@example.com"
    mock_stub.CreateUser.assert_called_once()


# -------------------------------------------------------------------------
# TEST: List Users
# -------------------------------------------------------------------------
def test_list_users(mock_stub):
    mock_stub.ListUsers.return_value = user_pb2.ListUsersResponse(
        users=[
            user_pb2.UserResponse(id=1, email="a@example.com"),
            user_pb2.UserResponse(id=2, email="b@example.com"),
        ]
    )
    resp = user_client.list_users()
    assert len(resp.users) == 2
    mock_stub.ListUsers.assert_called_once()


# -------------------------------------------------------------------------
# TEST: Get User Address
# -------------------------------------------------------------------------
def test_get_user_address(mock_stub):
    mock_stub.GetUserAddress.return_value = user_pb2.UserAddressResponse(
        user_id=1, street="123 Main St", city="SG", postal_code="123456"
    )
    resp = user_client.get_user_address(1)
    assert resp.street == "123 Main St"
    mock_stub.GetUserAddress.assert_called_once()


# -------------------------------------------------------------------------
# TEST: Add User Address
# -------------------------------------------------------------------------
def test_add_user_address(mock_stub):
    mock_stub.AddUserAddress.return_value = user_pb2.UserAddressResponse(
        user_id=1, street="456 New Rd", city="KL", postal_code="789012"
    )
    resp = user_client.add_user_address(
        1, "456 New Rd", "KL", "Selangor", "789012", "Malaysia"
    )
    assert resp.city == "KL"
    mock_stub.AddUserAddress.assert_called_once()
