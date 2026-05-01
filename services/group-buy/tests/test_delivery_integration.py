import asyncio
import grpc
from app.proto import delivery_pb2, delivery_pb2_grpc


async def main():
    async with grpc.aio.insecure_channel("delivery-service:50052") as channel:
        stub = delivery_pb2_grpc.DeliveryServiceStub(channel)

        # build the proper request that matches DeliveryOrderRequest
        request = delivery_pb2.DeliveryOrderRequest(
            groupbuy_id=1,
            current_participants=2,
            product_id="SKU-001",
            product_name="Tokyo Banana",
            participants=[
                delivery_pb2.ParticipantInfo(
                    user_id=101,
                    user_email="user1@example.com",
                    address=delivery_pb2.Address(
                        line1="123 Orchard Road",
                        city="Singapore",
                        state="SG",
                        country="Singapore",
                        post_code="238888",
                    ),
                    quantity_held=1,
                ),
                delivery_pb2.ParticipantInfo(
                    user_id=102,
                    user_email="user2@example.com",
                    address=delivery_pb2.Address(
                        line1="456 Clementi Ave",
                        city="Singapore",
                        state="SG",
                        country="Singapore",
                        post_code="129900",
                    ),
                    quantity_held=2,
                ),
            ],
        )

        try:
            response = await stub.CreateDeliveryOrder(request)
            print("✅ Delivery Response:")
            print(f"  success: {response.success}")
            print(f"  message: {response.message}")
            print(f"  tracking_id: {response.tracking_id}")
        except grpc.aio.AioRpcError as e:
            print(f"❌ gRPC error: {e.code()} - {e.details()}")


if __name__ == "__main__":
    asyncio.run(main())
