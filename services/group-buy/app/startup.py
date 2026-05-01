import asyncio
import uvicorn
from app.grpc_server.groupbuy_server import serve_grpc


async def main():
    # Run FastAPI (Uvicorn) + gRPC concurrently
    await asyncio.gather(
        serve_grpc(),  # your async gRPC server
        uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=False),
    )


if __name__ == "__main__":
    asyncio.run(main())
