import pytest
import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.user_service import UserService
from generated import user_pb2

import app.db as db
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# --- Patch DB for testing (SQLite in-memory, thread-safe) ---
db.engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False}
)
db.SessionLocal = sessionmaker(bind=db.engine)
db.Base.metadata.create_all(bind=db.engine)


@pytest.fixture
def service():
    """Instantiate real UserService (uses in-memory DB)."""
    return UserService()


def test_create_user(service):
    req = user_pb2.CreateUserRequest(
        email="ben@example.com",
        name="Ben Heng",
        picture="https://example.com/ben.jpg",
        google_id="google_123",
    )

    resp = service.CreateUser(req, None)
    assert resp.name == "Ben Heng"
    assert resp.email == "ben@example.com"


def test_get_user_by_id(service):
    # create user first
    create_req = user_pb2.CreateUserRequest(
        email="ben@example.com",
        name="Ben Heng",
        picture="https://example.com/ben.jpg",
        google_id="google_123",
    )
    created = service.CreateUser(create_req, None)

    # then fetch by ID
    req = user_pb2.GetUserByIdRequest(id=created.id)
    resp = service.GetUserById(req, None)

    assert resp.name == "Ben Heng"
    assert resp.email == "ben@example.com"
