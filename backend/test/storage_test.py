import sys
import argparse
import json

from pathlib import Path
from uuid import uuid4
from datetime import datetime, timezone, timedelta

BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE_DIR))

from services.storage import (
    upload_report,
    create_download_url
)


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--type",
        choices=["website", "vibe"],
        default="website"
    )

    parser.add_argument("--pdf", required=True)

    args = parser.parse_args()

    report_id = str(uuid4())
    pdf_path = Path(args.pdf)

    if not pdf_path.is_absolute():
        pdf_path = BASE_DIR / pdf_path

    # STEP 1. PDF 파일 확인
    print("[STEP 1] PDF file check")

    assert pdf_path.is_file(), f"PDF not found: {pdf_path}"

    print("[PASS]", pdf_path.name)

    # STEP 2. Storage 업로드
    print("\n[STEP 2] Upload PDF")

    result = upload_report(
        report_id=report_id,
        audit_type=args.type,
        pdf_path=pdf_path
    )

    print(json.dumps(result, ensure_ascii=False, indent=2))

    # STEP 3. 저장 경로 검증
    print("\n[STEP 3] Validate storage path")

    KST = timezone(timedelta(hours=9))

    date_folder = datetime.now(KST).strftime("%Y%m%d")
    expected_path = f"{args.type}/{date_folder}/{pdf_path.name}"

    assert result["storage_path"] == expected_path, (
        f"Invalid storage path: {result['storage_path']}"
    )

    print("[PASS]", expected_path)

    # STEP 4. 다운로드 URL 생성
    print("\n[STEP 4] Create signed URL")

    download_url = create_download_url(
        result["storage_path"]
    )

    assert download_url.startswith("https://")

    print("[PASS] Signed URL created")
    print("\n[DOWNLOAD URL]")
    print(download_url)

    print("\n[PASS] All storage tests passed")


if __name__ == "__main__":
    main()