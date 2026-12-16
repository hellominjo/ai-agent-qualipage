"""QualiPage order integration test."""

import sys
import argparse
import asyncio
import json

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE_DIR))

from services.order import (
    create_report_order,
    process_report_order
)

from database.orders import get_order
from database.reports import get_report


async def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--report-id",
        required=True
    )

    parser.add_argument(
        "--email",
        required=True
    )

    args = parser.parse_args()

    print("=" * 50)
    print("QualiPage Order Integration Test")
    print("=" * 50)


    # --------------------------------------
    # STEP 01. Create Order
    # --------------------------------------

    print("\n[STEP 01] Create order")

    order = await asyncio.to_thread(
        create_report_order,
        report_id=args.report_id,
        email=args.email
    )

    print("[PASS] Order created")
    print("[ORDER ID]", order["id"])


    # --------------------------------------
    # STEP 02. Validate Order
    # --------------------------------------

    print("\n[STEP 02] Validate order")

    saved_order = await asyncio.to_thread(
        get_order,
        order["id"]
    )

    assert saved_order["report_id"] == args.report_id

    assert saved_order["email"] == args.email.strip()

    assert saved_order["amount"] == 0

    assert saved_order["currency"] == "KRW"

    assert saved_order["status"] == "paid"

    assert saved_order["payment_provider"] == "free"

    assert saved_order["payment_id"] is None

    assert saved_order["paid_at"] is None

    print("[PASS] Order validated")


    # --------------------------------------
    # STEP 03. Process Order
    # --------------------------------------

    print("\n[STEP 03] Process order")

    result = await process_report_order(
        order["id"]
    )

    assert result["status"] == "completed"

    print("[PASS] Order processed")

    # --------------------------------------
    # STEP 04. Validate Premium Report
    # --------------------------------------

    print("\n[STEP 04] Validate premium report")

    report = await asyncio.to_thread(
        get_report,
        args.report_id
    )

    assert report["premium_status"] == "completed"

    assert report["premium_report"]

    assert report["premium_generated_at"]

    print("[PASS] Premium report validated")


    # --------------------------------------
    # STEP 05. Validate PDF Storage
    # --------------------------------------

    print("\n[STEP 05] Validate PDF storage")

    assert report["storage_path"]

    assert report["file_name"].endswith(".pdf")

    assert report["file_size"] > 0

    assert report["uploaded_at"]

    print("[PASS] PDF storage validated")


    # --------------------------------------
    # STEP 06. Validate Email Delivery
    # --------------------------------------

    print("\n[STEP 06] Validate email delivery")

    assert report["delivery_status"] == "sent"

    assert report["delivered_at"]

    assert report["delivery_message_id"]

    assert report["delivery_error"] is None

    assert (
        report["delivery_message_id"]
        == result["message_id"]
    )

    print("[PASS] Email delivery validated")


    # --------------------------------------
    # Test Result
    # --------------------------------------

    # 주문 처리 상태 최종 검증

    final_order = await asyncio.to_thread(
        get_order,
        order["id"],
    )

    assert final_order["processing_status"] == "completed"
    assert final_order["current_step"] == 5
    assert final_order["completed_at"] is not None
    assert final_order["processing_error"] is None

    print("[PASS] Order processing status")
    print(f"       Status: {final_order['processing_status']}")
    print(f"       Current step: {final_order['current_step']}")
    print(f"       Completed at: {final_order['completed_at']}")

    print()
    print("=" * 50)
    print("ALL ORDER TESTS PASSED")
    print("=" * 50)

    print(json.dumps(
        result,
        ensure_ascii=False,
        indent=2
    ))


if __name__ == "__main__":

    asyncio.run(main())