import grpc
from app.proto import payment_pb2, payment_pb2_grpc

PAYMENT_SERVICE_ADDR = "payment-service.groupbuy.local:9091"  # or localhost:50051 depending on docker network


# ----------------------------------------------------------------------
# Utility to open channel and stub
# ----------------------------------------------------------------------
def get_payment_stub():
    channel = grpc.insecure_channel(PAYMENT_SERVICE_ADDR)
    stub = payment_pb2_grpc.PaymentApiServiceStub(channel)
    return stub


# ----------------------------------------------------------------------
# 1. Health Check
# ----------------------------------------------------------------------
def check_payment_health():
    stub = get_payment_stub()
    try:
        response = stub.HealthCheck(payment_pb2.EmptyRequest())
        return response.status == 200, response.message
    except grpc.RpcError as e:
        print(f"[PaymentClient] Health check failed: {e.details()}")
        return False, "Payment service unavailable"


# ----------------------------------------------------------------------
# 2. Get Payment Link (Deposit Payment)
# ----------------------------------------------------------------------
def get_payment_link(
    buyer_email: str,
    seller_email: str,
    group_buy_id: int,
    total_price: float,
    item_title: str,
    address: dict,
    trans_type: str = "DEPOSIT",
):
    """
    Requests PaymentService to generate an escrow payment link.
    Used when user creates or joins a group.
    """
    print("[DEBUG] Entered get_payment_link()")
    stub = get_payment_stub()
    print("[DEBUG] Got stub:", stub)
    try:
        request = payment_pb2.PaymentLinkRequest(
            buyer_email=buyer_email,
            seller_email=seller_email,
            group_buy_id=group_buy_id,
            total_price=total_price,
            item_title=item_title,
            address=payment_pb2.Address(
                line1=address["line1"],
                city=address["city"],
                state=address["state"],
                country=address["country"],
                post_code=address["post_code"],
            ),
            trans_type=trans_type,
        )
        response = stub.GetPaymentLink(request)
        print("[DEBUG] gRPC response received:", response)
        return response.success, response.message, response.payment_link
    except grpc.RpcError as e:
        print(f"[PaymentClient] GetPaymentLink failed: {e.details()}")
        return False, f"gRPC Error: {e.details()}", None


# ----------------------------------------------------------------------
# 3. Refund Payment (Individual or Group)
# ----------------------------------------------------------------------
def refund_payment(
    buyer_email_list: list[str], group_buy_id: int, trans_type: str = "INDIVIDUAL"
):
    """
    Requests PaymentService to refund deposits.
    Accepts multiple buyer emails (repeated field).
    trans_type = "INDIVIDUAL" or "GROUP"
    """
    stub = get_payment_stub()
    try:
        request = payment_pb2.RefundRequest(
            buyer_email=buyer_email_list,  # repeated field
            group_buy_id=group_buy_id,
            trans_type=trans_type,
        )
        response = stub.RefundPayment(request)
        return response.success, response.message
    except grpc.RpcError as e:
        print(f"[PaymentClient] RefundPayment failed: {e.details()}")
        return False, f"gRPC Error: {e.details()}"


# ----------------------------------------------------------------------
# 4. Update GroupBuy ID (temp → real)
# ----------------------------------------------------------------------
def update_group_buy_id(old_group_buy_id: int, new_group_buy_id: int):
    """
    Called by GroupBuy after group creation to update PaymentService mapping.
    """
    stub = get_payment_stub()
    try:
        request = payment_pb2.UpdateGroupBuyIdRequest(
            old_group_buy_id=old_group_buy_id, new_group_buy_id=new_group_buy_id
        )
        response = stub.UpdateGroupBuyId(request)
        return response.success, response.message
    except grpc.RpcError as e:
        print(f"[PaymentClient] UpdateGroupBuyId failed: {e.details()}")
        return False, f"gRPC Error: {e.details()}"


# ----------------------------------------------------------------------
# 5. Release Payment to Seller
# ----------------------------------------------------------------------
def release_payment(group_buy_id: int, delivery_success: bool = True):
    """
    Triggers PaymentService to release escrow funds to the seller
    once the group buy is successful and (optionally) delivery confirmed.

    Args:
        group_buy_id (int): The group buy ID for which to release payment.
    Returns:
        tuple[bool, str]: (success, message)
    """
    stub = get_payment_stub()
    try:
        request = payment_pb2.ReleasePaymentRequest(group_buy_id=group_buy_id)
        response = stub.ReleasePayment(request)
        print(f"[PaymentClient] ReleasePayment → {response.message}")
        return response.success, response.message
    except grpc.RpcError as e:
        print(f"[PaymentClient] ReleasePayment failed: {e.details()}")
        return False, f"gRPC Error: {e.details()}"
