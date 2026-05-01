# app/grpc_client.py
import os
import grpc
from app.pb import groupbuy_pb2, groupbuy_pb2_grpc

# GROUPBUY_GRPC_ADDR = os.getenv("GROUPBUY_GRPC_ADDR", "localhost:50050")
# --------------------------------------------------------------------------- #
#                        ⚙️ CONFIGURATION                                      #
# --------------------------------------------------------------------------- #
GROUPBUY_GRPC_ADDR = os.getenv("GROUPBUY_GRPC_ADDR", "groupbuy-service:50050")


# --------------------------------------------------------------------------- #
#                      🔗 GROUPBUY CALLBACK CLIENT                             #
# --------------------------------------------------------------------------- #
async def notify_groupbuy_status(
    groupbuy_id: int, refund: bool, reason: str = ""
) -> bool:
    """
    Notify GroupBuy service about delivery outcome via gRPC callback.

    Calls DeliveryStatusCallback() on the GroupBuy gRPC service.
    """
    print(f"\n📡 [notify_groupbuy_status] → Connecting to {GROUPBUY_GRPC_ADDR}")
    print(f"🧾 groupbuy_id={groupbuy_id}, refund={refund}, reason='{reason}'")

    # detect correct stub (some .proto files use different service names)
    stub_class = None
    if hasattr(groupbuy_pb2_grpc, "GroupBuyServiceStub"):
        stub_class = groupbuy_pb2_grpc.GroupBuyServiceStub
    elif hasattr(groupbuy_pb2_grpc, "GroupBuyCallbackServiceStub"):
        stub_class = groupbuy_pb2_grpc.GroupBuyCallbackServiceStub
    else:
        print(
            "💥 [notify_groupbuy_status] No valid stub class found in groupbuy_pb2_grpc."
        )
        return False

    try:
        async with grpc.aio.insecure_channel(GROUPBUY_GRPC_ADDR) as channel:
            stub = stub_class(channel)
            req = groupbuy_pb2.DeliveryStatusRequest(
                groupbuy_id=groupbuy_id,
                refund=refund,
            )

            print(
                "🚀 [notify_groupbuy_status] Sending DeliveryStatusCallback() request..."
            )
            resp = await stub.DeliveryStatusCallback(req, timeout=20.0)

            if resp.success:
                print(
                    f"✅ [notify_groupbuy_status] Callback succeeded → {resp.message}"
                )
            else:
                print(
                    f"⚠️  [notify_groupbuy_status] Callback returned failure → {resp.message}"
                )
            return resp.success

    except grpc.aio.AioRpcError as e:
        print(
            f"❌ [notify_groupbuy_status] gRPC error: {e.code().name} - {e.details()}"
        )
        return False
    except Exception as e:
        print(f"💥 [notify_groupbuy_status] Unexpected error: {e}")
        return False
