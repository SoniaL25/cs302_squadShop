import grpc
from app.proto import catalog_pb2, catalog_pb2_grpc

CATALOG_SERVICE_ADDR = "catalog-service.groupbuy.local:9090"  # adjust if needed


# ---------------------------------------------------------------------
# Utility: Open a gRPC channel and return stub
# ---------------------------------------------------------------------
def get_catalog_stub():
    """
    Creates a gRPC channel and returns a CatalogServiceStub.
    """
    channel = grpc.insecure_channel(CATALOG_SERVICE_ADDR)
    return catalog_pb2_grpc.CatalogServiceStub(channel)


# ---------------------------------------------------------------------
# 1. Get Product Details
# ---------------------------------------------------------------------
def get_product_details(product_id: str):
    """
    Fetch detailed product info from Catalog Service.
    """
    print("GET_PRODUCT_DETAIL Im HERE!")
    stub = get_catalog_stub()
    try:
        print("GET_PRODUCT_DETAIL 1")
        request = catalog_pb2.ProductRequest(productId=str(product_id))
        print("GET_PRODUCT_DETAIL 2")
        response = stub.GetProductDetails(request)
        print("GET_PRODUCT_DETAIL 3")
        return response
    except grpc.RpcError as e:
        print(f"[CatalogClient] GetProductDetails failed: {e.details()}")
        raise


# ---------------------------------------------------------------------
# 2. Reserve Stock (used when user initiates a groupbuy)
# ---------------------------------------------------------------------
def reserve_stock(product_id: str, quantity: int):
    """
    Requests Catalog Service to reserve stock (hold temporarily).
    """
    stub = get_catalog_stub()
    try:
        request = catalog_pb2.StockRequest(productId=str(product_id), quantity=quantity)
        response = stub.ReserveStock(request)
        print(
            f"[CatalogClient] Reserved {quantity} units of {product_id}, available={response.available}"
        )
        return response
    except grpc.RpcError as e:
        print(f"[CatalogClient] ReserveStock failed: {e.details()}")
        raise


# ---------------------------------------------------------------------
# 3. Release Stock (used when refund occurs)
# ---------------------------------------------------------------------
def release_stock(product_id: str, quantity: int):
    """
    Releases reserved stock back to Catalog when:
    - deposit or full refund occurs,
    - payment fails or user leaves group.
    """
    stub = get_catalog_stub()
    try:
        request = catalog_pb2.StockRequest(productId=str(product_id), quantity=quantity)
        response = stub.ReleaseStock(request)
        if response.available:
            print(
                f"[CatalogClient] Released {quantity} of {product_id}. Remaining: {response.remainingStock}"
            )
        else:
            print(
                f"[CatalogClient] ReleaseStock failed for {product_id}. Remaining: {response.remainingStock}"
            )
        return response.available
    except grpc.RpcError as e:
        print(f"[CatalogClient] ReleaseStock failed: {e.details()}")
        return False


# ---------------------------------------------------------------------
# 4. Check Stock
# ---------------------------------------------------------------------
def check_stock(product_id: str, quantity: int):
    """
    Check if requested quantity is available for reservation.
    """
    stub = get_catalog_stub()
    try:
        request = catalog_pb2.StockRequest(productId=str(product_id), quantity=quantity)
        response = stub.CheckStock(request)
        return response.available, response.remainingStock
    except grpc.RpcError as e:
        print(f"[CatalogClient] CheckStock failed: {e.details()}")
        raise


# ---------------------------------------------------------------------
# 5. Reduce Stock (used after successful final payment)
# ---------------------------------------------------------------------
def reduce_stock(product_id: str, quantity: int):
    """
    Permanently reduces stock (after payment completion / order shipped).
    """
    stub = get_catalog_stub()
    try:
        request = catalog_pb2.ReduceStockRequest(
            productId=str(product_id), quantity=quantity
        )
        response = stub.ReduceStock(request)
        if response.available:
            print(
                f"[CatalogClient] Reduced stock for {product_id} by {quantity}. Remaining: {response.remainingStock}"
            )
        else:
            print(
                f"[CatalogClient] ReduceStock failed for {product_id}. Remaining: {response.remainingStock}"
            )
        return response.available
    except grpc.RpcError as e:
        print(f"[CatalogClient] ReduceStock failed: {e.details()}")
        return False
