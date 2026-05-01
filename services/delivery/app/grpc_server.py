# app/grpc_server.py
from __future__ import annotations
import grpc
from typing import Optional
from grpc_reflection.v1alpha import reflection
from app.events import auto_deliver_all_recipients, AUTO_DELIVER_ON_CREATE


# ✅ Import from app.pb instead of local directory (so Docker + imports work)
from app.pb import delivery_pb2, delivery_pb2_grpc


# ✅ Import db module (not SessionLocal directly)
from app import db
from app.models import Delivery, Recipient, DeliveryStatus


def _gbid(v) -> int:
    """Convert groupbuy_id safely to int (proto sends int64)."""
    return int(v)


# --------------------------------------------------------------------------- #
#                              gRPC SERVICE CLASS                              #
# --------------------------------------------------------------------------- #
class DeliveryServiceServicer(delivery_pb2_grpc.DeliveryServiceServicer):
    async def CreateDeliveryOrder(
        self, request: delivery_pb2.DeliveryOrderRequest, context
    ):
        groupbuy_id = _gbid(request.groupbuy_id)
        print(
            f"\n[CALL] ➡️ CreateDeliveryOrder() received for groupbuy_id={groupbuy_id}"
        )
        print(
            f"[DEBUG] product_id={request.product_id}, product_name={request.product_name}"
        )
        print(f"[DEBUG] participant_count={len(request.participants)}")

        # ✅ Safety check — helps debug uninitialized DBs
        if db.SessionLocal is None:
            print("[ERROR] ❌ Database not initialized — SessionLocal is None!")
            raise RuntimeError(
                "Database not initialized. Did you forget to call init_engine() before starting gRPC?"
            )

        # ✅ Create async DB session
        async with db.SessionLocal() as session:
            # 1️⃣ Check if delivery already exists (idempotency)
            existing = await session.get(Delivery, groupbuy_id)
            if existing:
                print(
                    f"[DEBUG] Delivery already exists for groupbuy_id={groupbuy_id}, skipping creation."
                )
                return delivery_pb2.DeliveryOrderResponse(
                    success=True,
                    message=f"Delivery already exists for groupbuy {groupbuy_id}",
                    tracking_id=str(groupbuy_id),
                )

            print("[DB] Creating new Delivery record...")

            # 2️⃣ Create a new delivery record
            delivery = Delivery(
                groupbuy_id=groupbuy_id,
                product_id=request.product_id,
                product_name=request.product_name,
                total_recipients=len(request.participants),
                status=DeliveryStatus.CREATED,
            )

            # 3️⃣ Add recipients
            for p in request.participants:
                addr = p.address
                qty = getattr(p, "quantity", 1) or 1
                recipient = Recipient(
                    groupbuy_id=int(request.groupbuy_id),
                    user_id=int(p.user_id),
                    address_line1=addr.line1,
                    city=addr.city,
                    state=addr.state,
                    country=addr.country,
                    postal_code=addr.post_code,
                    quantity=int(qty),
                )
                delivery.recipients.append(recipient)
                print(f"[DB] ➕ Added recipient user_id={p.user_id}, city={addr.city}")

            # 4️⃣ Save delivery + recipients
            session.add(delivery)
            await session.commit()
            print(
                f"[DB] ✅ Delivery committed successfully for groupbuy_id={groupbuy_id}"
            )

            # 5️⃣ Instantly mark as delivered (auto-deliver)
            if AUTO_DELIVER_ON_CREATE:
                print("[AUTO] 🚚 Auto-delivering all recipients immediately...")
                updated = await auto_deliver_all_recipients(session, delivery)
                print(
                    f"[AUTO] ✅ Auto-delivered {updated} recipients. "
                    f"Delivery {groupbuy_id} now in status={delivery.status}."
                )

        # 6️⃣ Return gRPC response
        print(
            f"[RETURN] ✅ gRPC CreateDeliveryOrder completed for groupbuy_id={groupbuy_id}\n"
        )
        return delivery_pb2.DeliveryOrderResponse(
            success=True,
            message=f"Delivery created and auto-delivered for groupbuy {groupbuy_id}",
            tracking_id=str(groupbuy_id),
        )


# --------------------------------------------------------------------------- #
#                           gRPC SERVER LIFECYCLE MGMT                        #
# --------------------------------------------------------------------------- #
_grpc_server: Optional[grpc.aio.Server] = None


async def start_grpc_server(host: str = "[::]", port: int = 50052):
    """Start the gRPC server. Should be called inside FastAPI startup()"""
    global _grpc_server
    if _grpc_server:
        print("[gRPC] ⚠️ Server already running — skipping duplicate start.")
        return _grpc_server

    print(f"[BOOT] 🚀 Initializing gRPC server on {host}:{port} ...")
    srv = grpc.aio.server()
    delivery_pb2_grpc.add_DeliveryServiceServicer_to_server(
        DeliveryServiceServicer(), srv
    )

    print("[BOOT] 🔗 Binding insecure port...")
    srv.add_insecure_port(f"{host}:{port}")

    # ✅ Enable reflection for grpcurl debugging
    SERVICE_NAMES = (
        delivery_pb2.DESCRIPTOR.services_by_name["DeliveryService"].full_name,
        reflection.SERVICE_NAME,
    )
    reflection.enable_server_reflection(SERVICE_NAMES, srv)

    await srv.start()
    print(
        f"[READY] ✅ DeliveryService gRPC server started successfully on {host}:{port}"
    )
    _grpc_server = srv
    return srv


async def stop_grpc_server(grace: float = 0):
    """Stop the gRPC server cleanly (FastAPI shutdown hook)"""
    global _grpc_server
    if _grpc_server:
        print("[STOP] 🛑 Stopping DeliveryService gRPC server...")
        await _grpc_server.stop(grace)
        print("[STOP] ✅ DeliveryService gRPC server stopped.")
        _grpc_server = None
    else:
        print("[STOP] ⚠️ No gRPC server instance found to stop.")
