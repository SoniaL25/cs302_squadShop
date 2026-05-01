# =========================
#   GroupBuy Dockerfile
# =========================
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Copy only dependency list first (for better caching)
COPY requirements.txt requirements.txt

# Install build dependencies & Python libs
RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential \
        python3-dev \
    && pip install --no-cache-dir -r requirements.txt \
    && pip install --no-cache-dir grpcio grpcio-tools \
    && pip install --no-cache-dir asyncpg psycopg2-binary \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

# Now copy the rest of the application
COPY . .

# Set Python path for module imports
ENV PYTHONPATH=/app

# Generate gRPC stubs (if not already generated)
RUN make protos

# Expose FastAPI (8000) and gRPC (50050)
EXPOSE 8000
EXPOSE 50050

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]