import grpc
from app.proto import delivery_pb2, delivery_pb2_grpc

DELIVERY_SERVICE_ADDRESS = (
    "delivery-service.groupbuy.local:50052"  # Adjust to your DeliveryService port
)


async def create_delivery_order(
    groupbuy_id: int,
    current_participants: int,
    product_id: int,
    product_name: str,
    participants: list,
):
    """
    Asynchronous gRPC client call to create a delivery order in DeliveryService.

    Args:
        groupbuy_id (int): The ID of the group buy.
        current_participants (int): Current number of participants.
        product_id (int): The ID of the product.
        product_name (str): The name of the product.
        participants (list[dict]): Each participant should include:
            - user_id
            - user_email
            - address { line1, city, state, country, post_code }
            - quantity_held

    Returns:
        tuple: (success, message, delivery_id)
    """
    async with grpc.aio.insecure_channel(DELIVERY_SERVICE_ADDRESS) as channel:
        stub = delivery_pb2_grpc.DeliveryServiceStub(channel)

        # Build participant list
        participants_proto = []
        for p in participants:
            addr = p["address"]
            participants_proto.append(
                delivery_pb2.ParticipantInfo(
                    user_id=p["user_id"],
                    user_email=p["user_email"],
                    address=delivery_pb2.Address(
                        line1=addr["line1"],
                        city=addr["city"],
                        state=addr["state"],
                        country=addr["country"],
                        post_code=addr["post_code"],
                    ),
                    quantity_held=p["quantity_held"],
                )
            )

        request = delivery_pb2.DeliveryOrderRequest(
            groupbuy_id=groupbuy_id,
            current_participants=current_participants,
            product_id=str(product_id),
            product_name=product_name,
            participants=participants_proto,
        )

        try:
            response = await stub.CreateDeliveryOrder(request)
            return response.success, response.message, response.tracking_id
        except grpc.RpcError as e:
            print(f"[gRPC Error] Failed to call DeliveryService: {e.details()}")
            return False, f"DeliveryService error: {e.details()}", None
