import sys
import asyncio
import argparse
import copy
import json
import time

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(BASE_DIR))


from database.supabase import get_database
from database.reports import get_report
from database.audits import get_audit

from services.premium import process_premium_report
from services.pdf import generate_pdf

from utils.filename import generate_file_key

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
            "pending 상태의 신규 테스트 리포트가 필요합니다."
        )

    print("[PASS] Premium queued")


async def main(report_id: str):

    started_at = time.perf_counter()

    # 1. 기존 리포트 조회

    original = await get_report(report_id)

    assert original is not None

    assert original["premium_status"] == "pending"

    original_free = copy.deepcopy(
        original["free_report"]
    )

    print("[PASS] Existing report loaded")

    # 2. Audit 데이터 확인

    audit_record = await get_audit(
        original["audit_id"]
    )

    assert audit_record is not None

    audit = audit_record["raw_data"]

    audit_type = audit.get(
        "audit_type",
        "website"
    )

    assert audit.get("status") == "completed", (
        "기본 진단이 완료된 테스트 데이터가 필요합니다."
    )

    print("[PASS] Audit loaded")
    print("[TEST] Audit Type:", audit_type)
    print("[TEST] URL:", audit["url"])

    # 3. 스크린샷 확인

    browser = audit.get("browser") or {}

    from services.vision import load_screenshot

    screenshot = load_screenshot(browser)

    assert screenshot is not None, (
        "로컬 스크린샷을 찾을 수 없습니다."
    )

    print("[PASS] Screenshot loaded")

    # 4. Premium 생성 대기

    await queue_test_report(report_id)

    # 5. 실제 AI 분석 실행

    print("[TEST] Live AI generation started")

    await process_premium_report(
        report_id
    )

    # 6. Supabase 저장 결과 확인

    saved = await get_report(report_id)

    assert saved is not None

    print(
        "[TEST] Premium Status:",
        saved["premium_status"]
    )

    print(
        "[TEST] Premium Errors:",
        saved.get("premium_errors")
    )

    assert saved["premium_status"] == "completed"

    assert saved["premium_generated_at"] is not None

    assert saved["premium_errors"] == []

    premium = saved["premium_report"]

    assert isinstance(premium, dict)

    print("[PASS] Premium report saved")

    # 7. Premium 데이터 검증

    assert premium["audit_type"] == audit_type

    assert premium["summary"]

    assert premium["scores"] == audit["scores"]

    assert premium["health_score"] == (
        original_free.get("health_score")
    )

    assert isinstance(premium["issues"], list)

    assert isinstance(premium["strengths"], list)

    assert isinstance(premium["quick_wins"], list)

    assert isinstance(
        premium["improvement_roadmap"],
        list
    )

    assert premium["limitations"]

    master_prompt = premium["master_prompt"]

    assert isinstance(master_prompt, dict)

    assert master_prompt["title"].strip()

    assert master_prompt["prompt"].strip()

    assert len(master_prompt["prompt"]) <= 1000

    print("[PASS] Master Prompt validated")

    print(
        "[TEST] Master Prompt Length:",
        len(master_prompt["prompt"])
    )

    print("[PASS] Premium data validated")
    # 8. Vision 데이터 검증

    vision = premium["vision"]

    assert vision is not None
    assert vision["summary"]
    assert isinstance(vision["issues"], list)
    assert isinstance(vision["limitations"], list)

    # UX 개선 항목 최대 3개
    assert len(vision["issues"]) <= 3

    for issue in vision["issues"]:

        assert issue.get("evidence")
        assert issue.get("as_is")
        assert issue.get("to_be")
        assert issue.get("coding_prompt")

        # Bounding Box 검증
        assert "bounding_box" in issue

        bbox = issue.get("bounding_box")

        if bbox is not None:

            assert 0 <= bbox["x"] <= 1
            assert 0 <= bbox["y"] <= 1
            assert 0 < bbox["width"] <= 1
            assert 0 < bbox["height"] <= 1

    print("[PASS] Vision data validated")
    print("[PASS] Maximum 3 UX issues")


    # 8-1. Vision Box 데이터 검증

    assert "annotation" in vision

    annotation = vision["annotation"]

    if annotation is not None:

        assert annotation["annotated_count"] <= 3

        assert (
            annotation["annotated_count"]
            == len(annotation["annotations"])
        )

        assert annotation["image_width"] > 0
        assert annotation["image_height"] > 0

        filename = annotation.get(
            "annotated_filename"
        )

        if filename:

            image_path = (
                BASE_DIR
                / "storage"
                / "annotations"
                / filename
            )

            assert image_path.is_file()
            assert image_path.stat().st_size > 0
            assert annotation["annotated_count"] > 0

            print("[PASS] Vision Box image exists")
            print("[IMAGE]", image_path)

        else:

            assert annotation["annotated_count"] == 0

            print("[INFO] No drawable bounding boxes")

        print(
            "[ANNOTATED COUNT]",
            annotation["annotated_count"]
        )

    else:

        print("[INFO] Vision Box image unavailable")

    print("[PASS] Vision Box result validated")

    # 9. Vibe 측정 데이터 검증

    if audit_type == "vibe":

        for key in [
            "observed_health_score",
            "coverage",
            "measured_categories",
            "partial_categories",
            "unmeasured_categories"
        ]:

            assert premium[key] == (
                original_free.get(key)
            )

        print("[PASS] Vibe measurement preserved")


    # 10. 무료 리포트 유지 확인

    assert saved["free_report"] == original_free

    assert saved["status"] == original["status"]

    print("[PASS] Free report preserved")


    # 11. 완료 리포트 재사용 확인

    reused = await process_premium_report(
        report_id
    )

    assert reused["premium_generated_at"] == (
        saved["premium_generated_at"]
    )

    assert reused["premium_report"] == premium

    print("[PASS] Completed report reused")

    # 12. 결과 파일 저장

    output_dir = BASE_DIR / "test" / "results"

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    # Response 메타데이터 및 Premium 분석 결과
    output_data = {
        "audit_id": saved["audit_id"],
        "report_id": saved["id"],
        "url": audit["url"],
        "device": audit["device"],
        "audit_type": audit_type,
        "status": saved["premium_status"],
        "generated_at": saved["premium_generated_at"],
        "premium": premium,
        "errors": saved.get("premium_errors") or []
    }

    # 공통 파일명 규칙 적용
    file_key = generate_file_key(
        url=output_data["url"],
        report_id=output_data["report_id"],
        generated_at=output_data["generated_at"]
    )

    output_path = (
        output_dir /
        f"premium_{audit_type}_{file_key}.json"
    )

    output_path.write_text(
        json.dumps(
            output_data,
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )

    # 13. PDF 자동 생성

    pdf_result = await generate_pdf(output_data)

    assert pdf_result["status"] == "completed"

    print("[PASS] PDF generated")
    
    elapsed = time.perf_counter() - started_at

    print("[TEST] Issues:", len(premium["issues"]))
    print("[TEST] Vision Issues:", len(vision["issues"]))
    print("[TEST] Elapsed:", round(elapsed, 2), "sec")
    print("[TEST] Output:", output_path)


    print("[PDF FILE]", pdf_result["filename"])
    print("[PDF PATH]", pdf_result["path"])
    print("[PDF PAGES]", pdf_result["page_count"])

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