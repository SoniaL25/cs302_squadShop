# import asyncio
# import pytest
# import pytest_asyncio
# import grpc

# # ✅ Always use absolute imports matching your proto package
# from app.proto import groupbuy_pb2, groupbuy_pb2_grpc
# from app.grpc_server.groupbuy_server import GroupBuyCallbackServiceServicer


# @pytest_asyncio.fixture(scope="module")
# async def grpc_server():
#     """Spin up a test gRPC server in the background for integration testing."""
#     server = grpc.aio.server()

#     # Register your servicer
#     groupbuy_pb2_grpc.add_GroupBuyCallbackServiceServicer_to_server(
#         GroupBuyCallbackServiceServicer(), server
#     )

#     # ✅ Print registered method names (cross-version safe)
#     print("[TEST DEBUG] Registered handlers:",
#           [m._method.decode() for h in server._state.generic_handlers for m in h._methods]
#           if hasattr(server, "_state") else "Cannot introspect handler (new grpc version)")

#     # Bind to a random port on localhost
#     port = server.add_insecure_port("127.0.0.1:0")
#     target = f"127.0.0.1:{port}"
#     print(f"[TEST DEBUG] Launching gRPC server on {target}")

#     # Start the server
#     await server.start()
#     await asyncio.sleep(0.3)  # give time to initialize

#     # Run server in background
#     bg_task = asyncio.create_task(server.wait_for_termination())

#     yield target  # <-- provide the endpoint to the test

#     print("[TEST DEBUG] Shutting down gRPC server")
#     bg_task.cancel()
#     try:
#         await server.stop(0)
#     except asyncio.CancelledError:
#         pass


# @pytest.mark.asyncio
# async def test_delivery_status_callback_integration(grpc_server):
#     """Integration test for DeliveryStatusCallback endpoint."""
#     async with grpc.aio.insecure_channel(grpc_server) as channel:
#         stub = groupbuy_pb2_grpc.GroupBuyCallbackServiceStub(channel)
#         req = groupbuy_pb2.DeliveryStatusRequest(groupbuy_id=1, refund=False)
#         print("[TEST DEBUG] Sending request to", grpc_server)

#         try:
#             response = await asyncio.wait_for(stub.DeliveryStatusCallback(req), timeout=5)
#             print("[TEST DEBUG] Response:", response)

#             assert response.success
#             assert "groupbuy_id" in response.message

#         except asyncio.TimeoutError:
#             pytest.fail("Timeout: gRPC call hung (no response from server)")
#         except grpc.aio.AioRpcError as e:
#             pytest.fail(f"gRPC Error: {e.code()} - {e.details()}")
