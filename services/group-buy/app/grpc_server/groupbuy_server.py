import grpc
from app.proto import groupbuy_pb2, groupbuy_pb2_grpc
from app.grpc_clients.payment_client import (
    get_payment_link,
    refund_payment,
    release_payment,
)
from app.grpc_clients.user_client import get_user_by_id, get_user_address
from app.grpc_clients.catalog_client import release_stock
from app.models import Group, Participant, GroupStatus, PendingGroup
from sqlalchemy import select
from app.db import get_session
from app.services.payment_logic import process_payment_callback_logic
from app.services.join_group_callback_logic import process_join_group_callback_logic
import asyncio
from concurrent import futures


class GroupBuyServiceServicer(groupbuy_pb2_grpc.GroupBuyServiceServicer):
    # ------------------------------------------------------------------
    # DELIVERY CALLBACK
    # ------------------------------------------------------------------
    async def DeliveryStatusCallback(self, request, context):
        groupbuy_id = request.groupbuy_id
        refund = request.refund

        print(
            f"[Callback] Delivery outcome received for GroupBuy {groupbuy_id}. Refund={refund}"
        )

        async for session in get_session():
            group = await session.get(Group, groupbuy_id)
            if not group:
                return groupbuy_pb2.DeliveryStatusResponse(
                    success=False, message=f"GroupBuy ID {groupbuy_id} not found."
                )

            result = await session.execute(
                select(Participant).where(Participant.group_id == groupbuy_id)
            )
            participants = result.scalars().all()

            if refund:
                print("[Callback] Triggering refunds for all participants.")
                group.status = GroupStatus.REFUNDED
                buyer_emails = []
                for p in participants:
                    user_info = get_user_by_id(p.user_id)
                    buyer_emails.append(user_info.email)
                    release_stock(str(group.product_id), p.quantity_held)
                    p.payment_link_full = None

                success, msg = refund_payment(
                    buyer_email_list=buyer_emails,
                    group_buy_id=groupbuy_id,
                    trans_type="DEPOSIT",
                )
                message = (
                    f"Refunds processed successfully for {len(buyer_emails)} participants."
                    if success
                    else f"Refund process failed: {msg}"
                )
            else:
                print("[Callback] Triggering full product payment collection.")
                group.status = GroupStatus.FINALISED_PAYMENT
                for p in participants:
                    user_info = get_user_by_id(p.user_id)
                    user_address = get_user_address(user_info.id)
                    success, msg, payment_link = get_payment_link(
                        buyer_email=user_info.email,
                        seller_email=group.seller_email,
                        group_buy_id=groupbuy_id,
                        total_price=30.0 * p.quantity_held,
                        item_title=group.product_name,
                        address={
                            "line1": user_address.street,
                            "city": user_address.city,
                            "state": user_address.state,
                            "country": user_address.country,
                            "post_code": user_address.postal_code,
                        },
                        trans_type="FULL",
                    )
                    if success:
                        p.payment_link_full = payment_link
                message = f"Full payment links stored for GroupBuy {groupbuy_id}"

            await session.commit()
            await session.close()
        return groupbuy_pb2.DeliveryStatusResponse(success=True, message=message)

    # ------------------------------------------------------------------
    # PAYMENT CALLBACK
    # ------------------------------------------------------------------
    async def PaymentCallback(self, request, context):
        buyer_email = request.buyer_email
        group_id = request.group_buy_id
        status = request.payment_status

        print(
            f"[gRPC Callback] Payment→GroupBuy | buyer={buyer_email or 'ALL'} | status={status} | group_id={group_id}"
        )

        try:
            async for session in get_session():  # ✅ async session context
                # ------------------------------------------------------------------
                # 1️⃣ Deposit paid event
                # ------------------------------------------------------------------
                if status == "DEPOSIT_PENDING_PAY":
                    print("DEPOSIT_PENDING_PAY entered")
                    try:
                        pending = await session.execute(
                            select(PendingGroup).where(PendingGroup.temp_id == group_id)
                        )
                        print("DEPOSIT_PENDING_PAY 2")
                        pending_group = pending.scalar_one_or_none()
                        print(
                            f"DEPOSIT_PENDING_PAY 3 | pending_group={bool(pending_group)}"
                        )

                        # pending_group will only exist if it's a create-group scenario
                        if pending_group:
                            print(
                                "DEPOSIT_PENDING_PAY 4 — invoking process_payment_callback_logic()"
                            )
                            try:
                                await process_payment_callback_logic(
                                    session, buyer_email, group_id, "SUCCESS"
                                )
                                print(
                                    "DEPOSIT_PENDING_PAY 4.1 — process_payment_callback_logic() finished OK ✅"
                                )
                            except Exception as e:
                                print(
                                    f"[ERROR] process_payment_callback_logic() failed: {e}"
                                )
                                raise
                        else:
                            print(
                                "DEPOSIT_PENDING_PAY 5 — invoking process_join_group_callback_logic()"
                            )
                            try:
                                await process_join_group_callback_logic(
                                    session, buyer_email, group_id, "SUCCESS"
                                )
                                print(
                                    "DEPOSIT_PENDING_PAY 5.1 — process_join_group_callback_logic() finished OK ✅"
                                )
                            except Exception as e:
                                print(
                                    f"[ERROR] process_join_group_callback_logic() failed: {e}"
                                )
                                raise

                        print("DEPOSIT_PENDING_PAY 6 — committing session")
                        await session.commit()

                    except Exception as e:
                        print(f"[ERROR] DEPOSIT_PENDING_PAY block failed: {e}")
                        raise

                # ------------------------------------------------------------------
                # 2️⃣ Deposit refunded
                # ------------------------------------------------------------------
                elif status == "DEPOSIT_REFUNDED":
                    print("[DEBUG] Entered DEPOSIT_REFUNDED branch")
                    print(f"[DEBUG] Group ID: {group_id}, Buyer Email: {buyer_email}")

                    try:
                        print("[DEBUG] Executing participant selection query...")
                        result = await session.execute(
                            select(Participant).join(Group).where(Group.id == group_id)
                        )
                        participants = result.scalars().all()
                        print(
                            f"[DEBUG] Retrieved {len(participants)} participants for group {group_id}"
                        )

                        for p in participants:
                            print(
                                f"[DEBUG] Checking participant ID={p.id}, User ID={p.user_id}"
                            )
                            user_info = get_user_by_id(p.user_id)
                            print(f"[DEBUG] Retrieved user info: {user_info.email}")

                            if user_info.email == buyer_email:
                                print(f"[DEBUG] Match found for buyer {buyer_email}")

                                result = await session.execute(
                                    select(Group).where(Group.id == group_id)
                                )
                                group = result.scalar_one_or_none()
                                print(f"[DEBUG] Retrieved group: {group}")

                                print(
                                    f"[DEBUG] Releasing stock for Product ID={group.product_id}, Quantity={p.quantity_held}"
                                )
                                release_stock(str(group.product_id), p.quantity_held)
                                print("[DEBUG] Stock released successfully")

                                await session.delete(p)
                                print(
                                    f"[GroupBuy] Removed participant {buyer_email} after refund (Participant ID={p.id})"
                                )
                            else:
                                print(
                                    f"[DEBUG] Skipping participant {p.id} (email: {user_info.email})"
                                )

                    except Exception as e:
                        print(
                            f"[ERROR] Exception during DEPOSIT_REFUNDED handling: {e}"
                        )
                        raise

                # ------------------------------------------------------------------
                # 3️⃣ Full payment received
                # ------------------------------------------------------------------
                elif status == "FULL_PENDING_PAY":
                    print("Processing FULL_PENDING_PAY")
                    result = await session.execute(
                        select(Participant).join(Group).where(Group.id == group_id)
                    )
                    participants = result.scalars().all()
                    for p in participants:
                        if get_user_by_id(p.user_id).email == buyer_email:
                            p.balance_paid = True
                            print(f"[GroupBuy] {buyer_email} completed full payment.")

                    await session.commit()

                    all_paid = all(p.balance_paid for p in participants)
                    if all_paid:
                        print(
                            f"[GroupBuy] All participants in group {group_id} paid. Triggering release."
                        )
                        try:
                            success, msg = release_payment(group_id)
                            print(
                                f"[GroupBuy] ReleasePayment result: success={success}, msg={msg}"
                            )
                        except Exception as e:
                            print(f"[GroupBuy] Failed to call ReleasePayment: {e}")
                    else:
                        unpaid_count = len(
                            [p for p in participants if not p.balance_paid]
                        )
                        print(
                            f"[GroupBuy] Waiting for {unpaid_count} more participant(s)."
                        )

                # ------------------------------------------------------------------
                # 4️⃣ Full released
                # ------------------------------------------------------------------
                elif status == "FULL_RELEASED":
                    print("Processing FULL_RELEASED")
                    group = await session.get(Group, group_id)
                    if group:
                        group.status = GroupStatus.COMPLETED

                # ------------------------------------------------------------------
                # 5️⃣ Full refunded
                # ------------------------------------------------------------------
                elif status == "FULL_REFUNDED":
                    print("Processing FULL_REFUNDED")
                    group = await session.get(Group, group_id)
                    if group:
                        group.status = GroupStatus.REFUNDED
                        result = await session.execute(
                            select(Participant).where(Participant.group_id == group_id)
                        )
                        for p in result.scalars().all():
                            release_stock(str(group.product_id), p.quantity_held)

                await session.commit()
                await session.close()

            print(f"[SUCCESS] PaymentCallback finished cleanly for {status}")
            return groupbuy_pb2.PaymentCallbackResponse(
                success=True, message=f"Processed {status}", group_id=group_id
            )

        except Exception as e:
            print(f"[FATAL ERROR] PaymentCallback failed at top-level: {e}")
            return groupbuy_pb2.PaymentCallbackResponse(
                success=False, message=str(e), group_id=group_id
            )


async def serve_grpc():
    server = grpc.aio.server()

    # Register your unified service
    groupbuy_pb2_grpc.add_GroupBuyServiceServicer_to_server(
        GroupBuyServiceServicer(), server
    )

    # Bind the server
    listen_addr = "[::]:50050"
    server.add_insecure_port(listen_addr)

    print(f"[gRPC] GroupBuyService running on {listen_addr}")

    # Start and keep running
    await server.start()
    await server.wait_for_termination()
