# Project Makefile
PROTO_DIR=app/proto
PB_DIR=app/pb

# Compile all proto files
proto:
	mkdir -p $(PB_DIR)
	touch $(PB_DIR)/__init__.py
	python3 -m grpc_tools.protoc -I $(PROTO_DIR) --python_out=$(PB_DIR) --grpc_python_out=$(PB_DIR) $(PROTO_DIR)/delivery.proto
	python3 -m grpc_tools.protoc -I $(PROTO_DIR) --python_out=$(PB_DIR) --grpc_python_out=$(PB_DIR) $(PROTO_DIR)/groupbuy.proto
	perl -pi -e 's/^import delivery_pb2 as /from . import delivery_pb2 as /' $(PB_DIR)/delivery_pb2_grpc.py
	perl -pi -e 's/^import groupbuy_pb2 as /from . import groupbuy_pb2 as /' $(PB_DIR)/groupbuy_pb2_grpc.py
	@echo "✅ Proto files compiled successfully!"

# Run your FastAPI app
run:
	uvicorn app.main:app --reload --port 8085

# Clean generated files
clean:
	rm -f $(PB_DIR)/*_pb2*.py
	@echo "🧹 Cleaned generated proto files."
