import grpc
from app.proto import payment_pb2, payment_pb2_grpc

PAYMENT_SERVICE_ADDR = "localhost:9091"


def test_get_payment_link():
    """Simulate a buyer getting a payment link from PaymentService"""
    channel = grpc.insecure_channel(PAYMENT_SERVICE_ADDR)
    stub = payment_pb2_grpc.PaymentApiServiceStub(channel)

    # Create request (dummy example)
    request = payment_pb2.PaymentLinkRequest(
        buyer_email="sonialimje25@gmail.com",
        seller_email="bunnyje03@gmail.com",
        group_buy_id=1,
        total_price=59.90,
        item_title="Tokyo Banana Gift Box",
        address=payment_pb2.Address(
            line1="123 Orchard Road",
            city="Singapore",
            state="SG",
            country="SG",
            post_code="238888",
        ),
        trans_type="DEPOSIT",  # or "FULL"
    )

    try:
        response = stub.GetPaymentLink(request, timeout=10)
        print("✅ GetPaymentLink RPC succeeded!")
        print(f"Success: {response.success}")
        print(f"Message: {response.message}")
        print(f"Payment Link: {response.payment_link}")
    except grpc.RpcError as e:
        print(f"❌ GetPaymentLink RPC failed: {e.code()} - {e.details()}")


if __name__ == "__main__":
    test_get_payment_link()
