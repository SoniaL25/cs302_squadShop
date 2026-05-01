import asyncio
from app.grpc_client import notify_groupbuy_status


async def main():
    # Case 1: normal successful delivery (refund=False)
    print("---- Testing success case ----")
    success = await notify_groupbuy_status(groupbuy_id=1, refund=False)
    print(f"✅ Success: {success}")

    # Case 2: failed delivery → refund=True
    print("\n---- Testing refund case ----")
    refund = await notify_groupbuy_status(groupbuy_id=1, refund=True)
    print(f"✅ Refund: {refund}")


if __name__ == "__main__":
    asyncio.run(main())
