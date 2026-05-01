import asyncio
import pytest
from starlette.testclient import TestClient
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from app.models import Base
from app.db import get_session
from app.test_app import build_test_app


# pytest-asyncio needs an event loop fixture on macOS sometimes
@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="function")
def client():
    """
    Build a fresh FastAPI app + brand new in-memory SQLite DB
    for each test function, create all tables, and return a synced
    TestClient that uses that DB.
    """

    # 1. Make isolated in-memory SQLite engine
    test_engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        future=True,
        echo=False,
    )

    # 2. Create tables on that engine BEFORE we serve requests
    async def init_models():
        async with test_engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    asyncio.get_event_loop().run_until_complete(init_models())

    # 3. Build session factory tied to this engine
    TestSessionLocal = async_sessionmaker(
        test_engine,
        expire_on_commit=False,
        class_=AsyncSession,
    )

    async def _override_get_session():
        async with TestSessionLocal() as session:
            yield session

    # 4. Build the minimal test app (no real gRPC client wire-up)
    app = build_test_app()

    # 5. Override the dependency so routes use our test DB session
    app.dependency_overrides[get_session] = _override_get_session

    # 6. Give pytest a TestClient bound to that app
    test_client = TestClient(app)

    # 7. Yield it to the test
    yield test_client

    # 8. Cleanup engine after test finishes
    asyncio.get_event_loop().run_until_complete(test_engine.dispose())
