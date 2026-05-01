# FROM python:3.12-slim

# WORKDIR /app
# RUN apt-get update && apt-get install -y build-essential && rm -rf /var/lib/apt/lists/*
# COPY requirements.txt .
# RUN pip install --no-cache-dir -r requirements.txt

# COPY . .
# EXPOSE 8002

# CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8002"]
# ===== Base stage =====
FROM python:3.12-slim AS base

WORKDIR /app

# Install system dependencies (for psycopg2 & grpc)
RUN apt-get update && \
    apt-get install -y build-essential libpq-dev && \
    rm -rf /var/lib/apt/lists/*

# Copy dependency file and install
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# ===== Final stage =====
FROM python:3.12-slim

WORKDIR /app

# Copy installed packages from build layer (optional optimization)
COPY --from=base /usr/local/lib/python3.12 /usr/local/lib/python3.12
COPY --from=base /usr/local/bin /usr/local/bin

# Copy your app code
COPY . .

# Compile proto files (correct paths)
# Compile proto files (generate relative imports)
RUN python -m grpc_tools.protoc -I=./protos \
    --python_out=./generated \
    --grpc_python_out=./generated \
    ./protos/user.proto \
    && sed -i 's/^import user_pb2/from . import user_pb2/' ./generated/user_pb2_grpc.py

# Environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# Expose FastAPI port
EXPOSE 8002 50051

# Healthcheck (optional)
HEALTHCHECK CMD curl --fail http://localhost:8002/ || exit 1

# Default run command
CMD ["python", "-m", "app.start"]