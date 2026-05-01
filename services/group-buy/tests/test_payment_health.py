import grpc
from app.proto import payment_pb2, payment_pb2_grpc

PAYMENT_SERVICE_ADDR = "localhost:9091"


def test_health_check():
    """Simple one-shot gRPC HealthCheck to Payment Service"""
    channel = grpc.insecure_channel(PAYMENT_SERVICE_ADDR)
    stub = payment_pb2_grpc.PaymentApiServiceStub(channel)
    try:
        response = stub.HealthCheck(payment_pb2.EmptyRequest(), timeout=5)
        print("✅ HealthCheck succeeded!")
        print(f"Status: {response.status}")
        print(f"Message: {response.message}")
    except grpc.RpcError as e:
        print(f"❌ HealthCheck failed: {e.code()} - {e.details()}")


if __name__ == "__main__":
    test_health_check()
