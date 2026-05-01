from fastapi import FastAPI
from app.auth.google_auth import router as google_router
from app.db import Base, engine

Base.metadata.create_all(bind=engine)

app = FastAPI(title="User Service")

app.include_router(google_router, prefix="/auth", tags=["Authentication"])


@app.get("/")
def root():
    return {"message": "User Service is running"}


@app.get("/health")
def health_check():
    return {"status": "ok"}
