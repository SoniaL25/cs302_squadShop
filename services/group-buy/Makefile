# --- VARIABLES ---
PROTO_SRC_DIR = app/proto
PYTHONPATH = app

# --- COMMANDS ---

# Generate Python gRPC stubs from .proto files
protos:
	@echo "[gRPC] Generating Python stubs from .proto files..."
	PYTHONPATH=. python -m grpc_tools.protoc \
		-I app/proto \
		--python_out=app/proto \
		--grpc_python_out=app/proto \
		app/proto/catalog.proto \
		app/proto/delivery.proto \
		app/proto/groupbuy.proto \
		app/proto/payment.proto \
		app/proto/user.proto
	@echo "[PATCH] Fixing imports in *_pb2_grpc.py files..."
	# macOS-compatible sed fix (BSD sed needs -i '')
	# Fix imports for Linux (Docker) and macOS automatically
	find app/proto -type f -name "*_pb2_grpc.py" -exec sed -i.bak 's/^import \(.*_pb2\)/from app.proto import \1/' {} \; && find app/proto -name "*.bak" -delete
	@echo "[gRPC] Proto generation complete."

# Run FastAPI app locally
run:
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Run formatters
format:
	black app tests
	isort app tests

# Run linters
lint:
	pylint app

# Run unit tests (if any)
test:
	pytest -v --disable-warnings

# Clean up Python cache and proto build artifacts
clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find $(PROTO_SRC_DIR) -type f -name "*.pyc" -delete
	find $(PROTO_SRC_DIR) -type f -name "*_pb2.py" -delete
	find $(PROTO_SRC_DIR) -type f -name "*_pb2_grpc.py" -delete
	@echo "[CLEAN] Removed cached and generated files."