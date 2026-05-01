FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PORT=8085

WORKDIR /app

# System deps if needed later (keep minimal)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential curl ca-certificates && \
    rm -rf /var/lib/apt/lists/*

# Install Python deps first (cache-friendly)
COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt

# Copy source
COPY . .

# Generate gRPC stubs inside the image (so image is self-contained)
RUN make proto

# Non-root user (optional but recommended)
RUN useradd -m appuser
USER appuser

# FastAPI (8085) + gRPC (50052)
EXPOSE 8085 50052

# Start FastAPI (startup hook starts gRPC server)
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8085"]
