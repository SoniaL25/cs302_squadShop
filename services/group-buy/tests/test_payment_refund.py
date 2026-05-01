import grpc
from app.proto import payment_pb2, payment_pb2_grpc

PAYMENT_SERVICE_ADDR = "localhost:9091"


def get_stub():
    channel = grpc.insecure_channel(PAYMENT_SERVICE_ADDR)
    return payment_pb2_grpc.PaymentApiServiceStub(channel)


def test_refund_payment():
    stub = get_stub()

    try:
        # 🧾 Fake example — match your existing buyer email + group ID
        request = payment_pb2.RefundRequest(
            buyer_email=["user1@example.com", "user2@example.com"],  # repeated field
            group_buy_id=1,
            trans_type="DEPOSIT",  # or "GROUP"
        )
        response = stub.RefundPayment(request)
        print("✅ RefundPayment RPC succeeded!")
        print(f"Success: {response.success}")
        print(f"Message: {response.message}")

    except grpc.RpcError as e:
        print(f"❌ RefundPayment RPC failed: {e.code()} - {e.details()}")


if __name__ == "__main__":
    test_refund_payment()
