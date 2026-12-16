import sys
import argparse
import json

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE_DIR))

from services.storage import (
    upload_report,
    create_download_url
)

from database.reports import (
    get_report,
    update_report_storage
)


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument("--report-id", required=True)

    parser.add_argument(
        "--type",
        choices=["website", "vibe"],
        default="website"
    )

    parser.add_argument("--pdf", required=True)

    args = parser.parse_args()

    pdf_path = Path(args.pdf)

    if not pdf_path.is_absolute():
        pdf_path = BASE_DIR / pdf_path

    # STEP 1. 기존 Report 조회
    print("[STEP 1] Get report")

    report = get_report(args.report_id)

    assert report["id"] == args.report_id

    print("[PASS] Report found")

    # STEP 2. PDF 업로드
    print("\n[STEP 2] Upload PDF")

    storage_result = upload_report(
        report_id=args.report_id,
        audit_type=args.type,
        pdf_path=pdf_path
    )

    print(json.dumps(
        storage_result,
        ensure_ascii=False,
        indent=2
    ))

    print("[PASS] PDF uploaded")

    # STEP 3. Report DB 업데이트
    print("\n[STEP 3] Update report storage")

    update_report_storage(
        report_id=args.report_id,
        storage_result=storage_result
    )

    print("[PASS] Report updated")

    # STEP 4. DB 저장 결과 확인
    print("\n[STEP 4] Validate report")

    report = get_report(args.report_id)

    assert report["storage_path"] == storage_result["storage_path"]
    assert report["file_name"] == pdf_path.name
    assert report["file_size"] == pdf_path.stat().st_size
    assert report["uploaded_at"] is not None

    result = {
        "id": report["id"],
        "storage_path": report["storage_path"],
        "file_name": report["file_name"],
        "file_size": report["file_size"],
        "uploaded_at": report["uploaded_at"],
        "delivery_status": report["delivery_status"]
    }

    print(json.dumps(
        result,
        ensure_ascii=False,
        indent=2
    ))

    print("[PASS] Report validated")

    # STEP 5. Signed URL 생성
    print("\n[STEP 5] Create signed URL")

    download_url = create_download_url(
        report["storage_path"]
    )

    assert download_url.startswith("https://")

    print("[PASS] Signed URL created")

    print("\n[PASS] All report tests passed")


if __name__ == "__main__":
    main()