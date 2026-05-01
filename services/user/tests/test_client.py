import grpc
from generated import user_pb2, user_pb2_grpc


def main():
    # 1️⃣ Connect to your local gRPC UserService
    print("🔗 Connecting to gRPC server on localhost:50051...")
    channel = grpc.insecure_channel("localhost:50051")
    stub = user_pb2_grpc.UserServiceStub(channel)

    # 2️⃣ Create a new user
    print("\n🧩 Creating a new user...")
    create_request = user_pb2.CreateUserRequest(
        email="ben@example.com",
        name="Ben Heng",
        picture="https://example.com/ben.jpg",
        google_id="google_123"
    )

    try:
        create_response = stub.CreateUser(create_request)
        print(f"✅ User created successfully: {create_response}")
    except grpc.RpcError as e:
        print(f"❌ CreateUser failed: {e.code()} - {e.details()}")
        return

    # 3️⃣ Fetch the same user by ID
    print("\n🔍 Fetching user by ID...")
    get_request = user_pb2.GetUserByIdRequest(id=create_response.id)
    try:
        get_response = stub.GetUserById(get_request)
        print(f"✅ User fetched: {get_response}")
    except grpc.RpcError as e:
        print(f"❌ GetUserById failed: {e.code()} - {e.details()}")

    # 4️⃣ Fetch by Google ID
    print("\n🔍 Fetching user by Google ID...")
    google_request = user_pb2.GetUserByGoogleIdRequest(google_id="google_123")
    try:
        google_response = stub.GetUserByGoogleId(google_request)
        print(f"✅ User fetched by Google ID: {google_response}")
    except grpc.RpcError as e:
        print(f"❌ GetUserByGoogleId failed: {e.code()} - {e.details()}")

    # 5️⃣ List all users
    print("\n📋 Listing all users...")
    try:
        list_response = stub.ListUsers(user_pb2.ListUsersRequest())
        for user in list_response.users:
            print(f" - {user.id}: {user.name} ({user.email})")
    except grpc.RpcError as e:
        print(f"❌ ListUsers failed: {e.code()} - {e.details()}")

    print("\n✅ All operations completed successfully.")


if __name__ == "__main__":
    main()
