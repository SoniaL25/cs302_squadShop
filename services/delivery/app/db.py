import os
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import declarative_base


Base = declarative_base()

# Initialize global variables so flake8 doesn’t complain
SessionLocal = None  # type: async_sessionmaker[AsyncSession] | None
_engine = None  # type: any


def init_engine(database_url: str | None = None, echo: bool = False):
    """
    Create an async engine + sessionmaker and store them globally.
    Safe to call from:
      - production startup (uses Postgres URL)
      - pytest (uses sqlite+aiosqlite:///:memory:)
    """
    global SessionLocal, _engine

    if database_url is None:
        # default to production DSN (Postgres)
        database_url = os.getenv(
            "DATABASE_URL",
            "postgresql+asyncpg://user:pass@localhost:5432/deliverydb",
        )

    _engine = create_async_engine(
        database_url,
        echo=echo,
        future=True,
    )

    SessionLocal = async_sessionmaker(
        bind=_engine,
        expire_on_commit=False,
        class_=AsyncSession,
    )

    return _engine


async def init_db():
    """
    Create all tables defined in SQLAlchemy models using the active engine.
    Call this once on startup after init_engine().
    """
    global _engine
    from app.models import Base  # import inside to avoid circular import issues

    if _engine is None:
        init_engine()

    async with _engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_session():
    """
    FastAPI dependency. Yields an AsyncSession from the active SessionLocal.

    - In normal runtime:
        main/startup code should have already called init_engine() with the real DB URL.

    - In tests:
        tests/conftest.py will call init_engine("sqlite+aiosqlite:///:memory:")
        BEFORE using the app, so SessionLocal will point at SQLite instead.
    """
    global SessionLocal
    if SessionLocal is None:
        # Fallback: if nothing initialized yet, assume prod.
        init_engine()

    async with SessionLocal() as session:  # type: ignore[misc]
        yield session
