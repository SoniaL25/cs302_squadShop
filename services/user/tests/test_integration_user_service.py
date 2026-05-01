import pytest
import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import grpc
from concurrent import futures
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# --- Patch DB for testing (SQLite in-memory, thread-safe) ---
import app.db as db
db.engine = create_engine(
    "sqlite:///file:shared_mem_db?mode=memory&cache=shared",
    connect_args={"check_same_thread": False, "uri": True}
)
db.SessionLocal = sessionmaker(bind=db.engine)
db.Base.metadata.create_all(bind=db.engine)

from app.user_service import UserService
from generated import user_pb2, user_pb2_grpc


@pytest.fixture(scope="module")
def grpc_server():
    """Start test gRPC server that shares same SQLite memory DB"""
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=2))
    user_pb2_grpc.add_UserServiceServicer_to_server(UserService(), server)
    port = server.add_insecure_port("[::]:50051")
    server.start()
    yield f"localhost:{port}"
    server.stop(None)


@pytest.fixture(autouse=True)
def setup_db():
    """Setup fresh in-memory DB for each test"""
    db.Base.metadata.create_all(bind=db.engine)
    yield
    db.Base.metadata.drop_all(bind=db.engine)


def test_create_and_get_user(grpc_server):
    """Integration test for creating and retrieving a user via gRPC"""
    channel = grpc.insecure_channel(grpc_server)
    stub = user_pb2_grpc.UserServiceStub(channel)

    # 1️⃣ Create a user
    create_req = user_pb2.CreateUserRequest(
        email="ben@example.com",
        name="Ben Heng",
        picture="https://example.com/ben.jpg",
        google_id="google_123"
    )
    create_resp = stub.CreateUser(create_req)
    assert create_resp.name == "Ben Heng"

    # 2️⃣ Get the same user by ID
    get_req = user_pb2.GetUserByIdRequest(id=create_resp.id)
    get_resp = stub.GetUserById(get_req)
    assert get_resp.email == "ben@example.com"
