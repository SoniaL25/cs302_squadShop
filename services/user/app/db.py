from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

import sys

if "pytest" in sys.modules and not os.getenv("DATABASE_URL"):
    DATABASE_URL = "sqlite:///./test.db"

load_dotenv()

DATABASE_URL = os.getenv(
    # "DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/userdb"
    "DATABASE_URL",
    "postgresql://postgres:postgres@user-postgres:5432/userdb",
)

# Handle SQLite correctly (including in-memory shared cache)
if DATABASE_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False}
    if ":memory:" in DATABASE_URL:
        DATABASE_URL = "sqlite:///file:memdb1?mode=memory&cache=shared&uri=true"
        connect_args["uri"] = True
    engine = create_engine(DATABASE_URL, connect_args=connect_args)
else:
    engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
