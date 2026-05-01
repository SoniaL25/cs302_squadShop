import asyncio, grpc
from app.pb import groupbuy_pb2, groupbuy_pb2_grpc


class GroupBuyCallbackService(groupbuy_pb2_grpc.GroupBuyCallbackServiceServicer):
    async def DeliveryStatusCallback(self, request, context):
        print(
            f"[Mock GB] Callback received: groupbuy_id={request.groupbuy_id} refund={request.refund}"
        )
        return groupbuy_pb2.DeliveryStatusResponse(success=True, message="ok")


async def serve():
    server = grpc.aio.server()
    groupbuy_pb2_grpc.add_GroupBuyCallbackServiceServicer_to_server(
        GroupBuyCallbackService(), server
    )
    server.add_insecure_port("0.0.0.0:50051")
    await server.start()
    print("[Mock GB] listening on 50051")
    await server.wait_for_termination()


if __name__ == "__main__":
    asyncio.run(serve())
