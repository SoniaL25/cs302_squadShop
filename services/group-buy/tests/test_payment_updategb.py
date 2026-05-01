import grpc
from app.proto import payment_pb2, payment_pb2_grpc

# Replace with your payment service host/port
PAYMENT_SERVICE_HOST = "localhost:9091"


def get_stub():
    channel = grpc.insecure_channel(PAYMENT_SERVICE_HOST)
    return payment_pb2_grpc.PaymentApiServiceStub(channel)


def test_update_group_buy_id():
    stub = get_stub()

    request = payment_pb2.UpdateGroupBuyIdRequest(
        old_group_buy_id=12345, new_group_buy_id=67890
    )

    try:
        response = stub.UpdateGroupBuyId(request)
        print("✅ Response:", response)
    except grpc.RpcError as e:
        print("❌ gRPC Error")
        print("Code:", e.code())
        print("Details:", e.details())


if __name__ == "__main__":
    test_update_group_buy_id()
