import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE_DIR))

import argparse
import asyncio
import time

from uuid import uuid4

import httpx


# ---------------------------------
# Configuration
# ---------------------------------

API_URL = "http://localhost:8000"

POLL_INTERVAL = 2
POLL_TIMEOUT = 300


# ---------------------------------
# Order Status API Test
# ---------------------------------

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

    print("=" * 60)
    print("ORDER STATUS API TEST")
    print("=" * 60)

    async with httpx.AsyncClient(
        base_url=API_URL,
        timeout=30.0
    ) as client:

        # ---------------------------------
        # 1. Create Order
        # ---------------------------------

        print("\n[TEST 01] Create order")

        response = await client.post(
            "/api/orders",
            json={
                "report_id": args.report_id,
                "email": args.email
            }
        )

        assert response.status_code == 202, response.text

        order = response.json()

        order_id = order["order_id"]
        access_token = order["access_token"]

        assert order["report_id"] == args.report_id
        assert order["status"] == "paid"
        assert order["payment_provider"] == "free"
        assert order["amount"] == 0
        assert order["processing_status"] == "pending"
        assert order["current_step"] == 0
        assert access_token

        print(f"Order ID: {order_id}")
        print("[PASS] Order created")

        order_path = f"/api/orders/{order_id}"

        headers = {
            "Authorization": f"Bearer {access_token}"
        }

        # ---------------------------------
        # 2. Missing Access Token
        # ---------------------------------

        print("\n[TEST 02] Missing access token")

        response = await client.get(
            order_path
        )

        assert response.status_code == 401, response.text

        print("[PASS] Missing token rejected")

        # ---------------------------------
        # 3. Invalid Access Token
        # ---------------------------------

        print("\n[TEST 03] Invalid access token")

        response = await client.get(
            order_path,
            headers={
                "Authorization": "Bearer invalid-token"
            }
        )

        assert response.status_code == 404, response.text

        print("[PASS] Invalid token rejected")

        # ---------------------------------
        # 4. Invalid Order ID
        # ---------------------------------

        print("\n[TEST 04] Nonexistent order")

        response = await client.get(
            f"/api/orders/{uuid4()}",
            headers=headers
        )

        assert response.status_code == 404, response.text

        print("[PASS] Nonexistent order rejected")

        # ---------------------------------
        # 5. Valid Access Token
        # ---------------------------------

        print("\n[TEST 05] Valid access token")

        response = await client.get(
            order_path,
            headers=headers
        )

        assert response.status_code == 200, response.text

        result = response.json()

        assert result["order_id"] == order_id
        assert result["report_id"] == args.report_id

        assert "email" not in result
        assert "access_token_hash" not in result
        assert "access_token" not in result

        assert (
            response.headers.get("cache-control")
            == "no-store"
        )

        print("[PASS] Order access verified")

        # ---------------------------------
        # 6. Polling
        # ---------------------------------

        print("\n[TEST 06] Order status polling")

        started_at = time.monotonic()

        previous_step = -1
        observed_steps = []

        while True:

            elapsed = time.monotonic() - started_at

            if elapsed >= POLL_TIMEOUT:

                raise TimeoutError(
                    "Order processing timeout"
                )

            response = await client.get(
                order_path,
                headers=headers
            )

            assert response.status_code == 200, response.text

            result = response.json()

            status = result["processing_status"]
            current_step = result["current_step"]
            message = result["message"]

            assert status in {
                "pending",
                "processing",
                "completed",
                "failed"
            }

            assert 0 <= current_step <= 5
            assert current_step >= previous_step

            if current_step != previous_step:

                observed_steps.append(current_step)

                print(
                    f"[POLLING] "
                    f"status={status} | "
                    f"step={current_step} | "
                    f"{message}",
                    flush=True
                )

                previous_step = current_step

            if status != "completed":

                assert result["download_url"] is None
                assert result["file_name"] is None

            if status == "completed":

                break

            if status == "failed":

                raise RuntimeError(
                    f"Order processing failed: {message}"
                )

            await asyncio.sleep(POLL_INTERVAL)

        print(f"Observed steps: {observed_steps}")
        print("[PASS] Order processing completed")

        # ---------------------------------
        # 7. Completion Validation
        # ---------------------------------

        print("\n[TEST 07] Completion validation")

        assert result["status"] == "paid"
        assert result["processing_status"] == "completed"
        assert result["current_step"] == 5
        assert result["delivery_status"] == "sent"
        assert result["completed_at"] is not None

        assert result["file_name"]
        assert result["file_name"].endswith(".pdf")
        assert result["download_url"]

        print(f"Order ID: {result['order_id']}")
        print(f"File Name: {result['file_name']}")
        print(f"Completed At: {result['completed_at']}")

        print("[PASS] Completion verified")

        # ---------------------------------
        # 8. PDF Download
        # ---------------------------------

        print("\n[TEST 08] PDF download")

        async with httpx.AsyncClient(
            timeout=60.0,
            follow_redirects=True
        ) as download_client:

            pdf_response = await download_client.get(
                result["download_url"]
            )

        assert pdf_response.status_code == 200

        assert pdf_response.content.startswith(
            b"%PDF-"
        )

        assert len(pdf_response.content) > 0

        print(
            f"PDF Size: "
            f"{len(pdf_response.content):,} bytes"
        )

        print("[PASS] PDF download verified")

        # ---------------------------------
        # Test Completed
        # ---------------------------------

        print("\n" + "=" * 60)
        print("ALL ORDER STATUS API TESTS PASSED")
        print("=" * 60)


if __name__ == "__main__":

    asyncio.run(main())