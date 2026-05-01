import grpc
from app.proto import user_pb2, user_pb2_grpc

# -------------------------------------------------------------------------
# Configuration
# -------------------------------------------------------------------------
# You can adjust this to match your Docker Compose or environment variable
USER_GRPC_SERVER = "user-service.groupbuy.local:50051"


# -------------------------------------------------------------------------
# Utility: Get stub connection
# -------------------------------------------------------------------------
def get_user_stub():
    """
    Creates and returns a gRPC stub (client proxy) for the UserService.
    """
    channel = grpc.insecure_channel(USER_GRPC_SERVER)
    stub = user_pb2_grpc.UserServiceStub(channel)
    return stub


# -------------------------------------------------------------------------
# Get user by ID
# -------------------------------------------------------------------------
def get_user_by_id(user_id: int):
    """
    Fetch user information by user_id via gRPC call to UserService.
    Returns: user_pb2.UserResponse
    """
    stub = get_user_stub()
    request = user_pb2.GetUserByIdRequest(id=user_id)
    try:
        response = stub.GetUserById(request)
        print(f"[DEBUG][UserService gRPC] ✔ GetUserById({user_id}) -> {response}")
        return response

    except grpc.RpcError as e:
        print(
            f"[DEBUG][UserService gRPC] ❌ RpcError for user {user_id}: {e.code()} {e.details()}"
        )
        raise  # re-throw so FastAPI handler catches it
    # response = stub.GetUserById(request)
    # return response


# -------------------------------------------------------------------------
# Get user by Google ID
# -------------------------------------------------------------------------
def get_user_by_google_id(google_id: str):
    """
    Fetch user information by Google ID.
    Returns: user_pb2.UserResponse
    """
    stub = get_user_stub()
    request = user_pb2.GetUserByGoogleIdRequest(google_id=google_id)
    response = stub.GetUserByGoogleId(request)
    return response


# -------------------------------------------------------------------------
# Get user by Email
# -------------------------------------------------------------------------
def get_user_by_email(email: str):
    """
    Fetch user information by email.
    This supports the new GetUserByEmail RPC in user.proto.
    Returns: user_pb2.UserResponse
    """
    stub = get_user_stub()
    request = user_pb2.GetUserByEmailRequest(email=email)
    response = stub.GetUserByEmail(request)
    return response


# -------------------------------------------------------------------------
# Create or register new user
# -------------------------------------------------------------------------
def create_user(email: str, name: str, picture: str, google_id: str):
    """
    Create a new user record in User Service.
    Returns: user_pb2.UserResponse
    """
    stub = get_user_stub()
    request = user_pb2.CreateUserRequest(
        email=email, name=name, picture=picture, google_id=google_id
    )
    response = stub.CreateUser(request)
    return response


# -------------------------------------------------------------------------
# List all users
# -------------------------------------------------------------------------
def list_users():
    """
    Retrieve all users from the User Service.
    Returns: user_pb2.ListUsersResponse
    """
    stub = get_user_stub()
    request = user_pb2.ListUsersRequest()
    response = stub.ListUsers(request)
    return response


# -------------------------------------------------------------------------
# Get user address
# -------------------------------------------------------------------------
def get_user_address(user_id: int):
    """
    Retrieve a user's saved address.
    Returns: user_pb2.UserAddressResponse
    """
    stub = get_user_stub()
    request = user_pb2.UserIdRequest(user_id=user_id)
    print("[DEBUG] request =", request)
    response = stub.GetUserAddress(request)
    return response


# -------------------------------------------------------------------------
# Add user address
# -------------------------------------------------------------------------
def add_user_address(
    user_id: int, street: str, city: str, state: str, postal_code: str, country: str
):
    """
    Add or update a user's address in User Service.
    Returns: user_pb2.UserAddressResponse
    """
    stub = get_user_stub()
    request = user_pb2.AddUserAddressRequest(
        user_id=user_id,
        street=street,
        city=city,
        state=state,
        postal_code=postal_code,
        country=country,
    )
    response = stub.AddUserAddress(request)
    return response
