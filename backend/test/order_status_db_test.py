print("[START] Order Status DB Test", flush=True)

import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE_DIR))

import argparse

from database.orders import (
    create_order,
    get_order,
    update_order_processing,
    create_order_access_token,
    verify_order_access_token,
    supabase,
)


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument("--report-id", required=True)
    parser.add_argument("--email", required=True)

    args = parser.parse_args()

    order_id = None

    try:

        # 01. 테스트 주문 생성
        order = create_order(
            report_id=args.report_id,
            email=args.email,
            amount=0,
            currency="KRW",
            payment_provider="free",
            status="paid",
        )

        order_id = order["id"]

        assert order["processing_status"] == "pending"
        assert order["current_step"] == 0

        print("[PASS] Order created")
        print(f"       Order ID: {order_id}")

        # 02. 조회 토큰 발급
        access_token = create_order_access_token(order_id)

        order = get_order(order_id)

        assert order["access_token_hash"]
        assert order["access_token_hash"] != access_token

        print("[PASS] Access token created")

        # 03. 정상 토큰 검증
        assert verify_order_access_token(
            order,
            access_token,
        )

        print("[PASS] Valid token verified")

        # 04. 잘못된 토큰 검증
        assert not verify_order_access_token(
            order,
            "invalid-token",
        )

        assert not verify_order_access_token(
            order,
            "",
        )

        print("[PASS] Invalid token rejected")

        # 05. 중복 토큰 발급 방지
        try:
            create_order_access_token(order_id)
        except ValueError:
            print("[PASS] Duplicate token issuance rejected")
        else:
            raise AssertionError(
                "Duplicate token issuance allowed"
            )

        # 06. 진행 단계 업데이트
        for step in range(1, 5):

            result = update_order_processing(
                order_id=order_id,
                status="processing",
                current_step=step,
            )

            assert result["processing_status"] == "processing"
            assert result["current_step"] == step

            print(f"[PASS] Processing step {step}")

        # 07. 실패 상태 확인
        result = update_order_processing(
            order_id=order_id,
            status="failed",
            current_step=4,
            error="test_generation_error",
        )

        assert result["processing_status"] == "failed"
        assert result["processing_error"] == "test_generation_error"
        assert result["completed_at"] is None

        print("[PASS] Failed status")

        # 08. 완료 상태 확인
        result = update_order_processing(
            order_id=order_id,
            status="completed",
            current_step=5,
        )

        assert result["processing_status"] == "completed"
        assert result["current_step"] == 5
        assert result["completed_at"]
        assert result["processing_error"] is None

        print("[PASS] Completed status")

        # 09. 최종 DB 조회
        order = get_order(order_id)

        assert order["processing_status"] == "completed"
        assert order["current_step"] == 5

        # 10. 잘못된 진행 단계 검증
        try:
            update_order_processing(
                order_id=order_id,
                status="processing",
                current_step=6,
            )
        except ValueError:
            print("[PASS] Invalid step rejected")
        else:
            raise AssertionError("Invalid step allowed")

        print("[PASS] Final database verification")
        print()
        print("ALL ORDER STATUS DB TESTS PASSED")

    finally:

        # 테스트용 주문만 삭제
        if order_id:
            (
                supabase.schema("qualipage")
                .table("orders")
                .delete()
                .eq("id", order_id)
                .execute()
            )

            print("[CLEANUP] Test order deleted")


if __name__ == "__main__":
    main()