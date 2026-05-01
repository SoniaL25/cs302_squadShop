import grpc
from app.proto import user_pb2, user_pb2_grpc

USER_SERVICE_HOST = "localhost"
USER_SERVICE_PORT = 50051


def test_get_user_by_email_real():
    email_to_test = "alpha@example.com"

    # Create a channel to the real gRPC server
    channel = grpc.insecure_channel(f"{USER_SERVICE_HOST}:{USER_SERVICE_PORT}")
    stub = user_pb2_grpc.UserServiceStub(channel)

    try:
        print(f"Requesting user info for email: {email_to_test}")
        request = user_pb2.GetUserByEmailRequest(email=email_to_test)
        print(f"Got Request: {request}")
        response = stub.GetUserByEmail(request)  # <-- error occurs here
        print("Response:", response)
    except grpc.RpcError as e:
        print(f"gRPC Error: code={e.code()} message={e.details()}")
