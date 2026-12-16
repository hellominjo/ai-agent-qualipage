import sys
import asyncio
import argparse
import copy

from pathlib import Path
from datetime import datetime, timezone
from unittest.mock import patch, AsyncMock


BASE_DIR = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(BASE_DIR))

from database.supabase import get_database
from database.reports import get_report

from services.premium import process_premium_report


async def queue_test_report(report_id: str):

    db = await get_database()

    response = await (
        db.table("reports")
        .update({
            "premium_status": "queued"
        })
        .eq("id", report_id)
        .eq("premium_status", "pending")
        .execute()
    )

    if not response.data:

        raise RuntimeError(
            "pending 상태의 테스트 리포트가 필요합니다."
        )

    print("[PASS] Premium queued")


def create_mock_result(report: dict):

    return {
        "report_id": report["id"],

        "audit_id": report["audit_id"],

        "status": "completed",

        "generated_at": datetime.now(
            timezone.utc
        ).isoformat(),

        "premium": {
            "schema_version": "1.0",

            "audit_type": report["free_report"].get(
                "audit_type",
                "website"
            ),

            "summary": "Premium DB 테스트 리포트",

            "scores": report["free_report"].get(
                "scores", {}
            ),

            "strengths": [],

            "issues": [],

            "quick_wins": [],

            "improvement_roadmap": [],

            "vision": {
                "summary": "Vision 테스트",
                "strengths": [],
                "issues": [],
                "limitations": []
            },

            "limitations": [
                "실제 AI 분석이 아닌 테스트 데이터입니다."
            ],

            "master_prompt": None
        },

        "errors": []
    }


async def main(report_id: str):

    # 1. 기존 리포트 조회

    original = await get_report(report_id)

    assert original is not None

    assert original["premium_status"] == "pending"

    original_free = copy.deepcopy(
        original["free_report"]
    )

    print("[PASS] Existing report loaded")

    # 2. 테스트 생성 상태 변경

    await queue_test_report(report_id)

    # 3. AI 분석 Mock

    with patch(
        "services.premium.generate_premium_report",
        new_callable=AsyncMock
    ) as mock_generator:

        mock_generator.return_value = (
            create_mock_result(original)
        )

        # 4. 동시 생성 요청

        result1, result2 = await asyncio.gather(
            process_premium_report(report_id),
            process_premium_report(report_id)
        )

        mock_generator.assert_awaited_once()

        print("[PASS] Duplicate generation prevented")

        # 5. 완료 후 재호출

        await process_premium_report(report_id)

        mock_generator.assert_awaited_once()

        print("[PASS] Completed report reused")

    # 6. Supabase 저장 결과 확인

    saved = await get_report(report_id)

    assert saved["premium_status"] == "completed"

    assert saved["premium_report"] is not None

    assert saved["premium_generated_at"] is not None

    assert saved["premium_errors"] == []

    print("[PASS] Premium report saved")

    # 7. 무료 리포트 변경 여부 확인

    assert saved["free_report"] == original_free

    assert saved["status"] == original["status"]

    print("[PASS] Free report preserved")

    print("\nALL TESTS PASSED")


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--report-id",
        required=True
    )

    args = parser.parse_args()

    asyncio.run(
        main(args.report_id)
    )