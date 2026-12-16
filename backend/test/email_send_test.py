import sys
import argparse
import json

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE_DIR))

from services.email import send_report_email
from services.storage import create_download_url

from database.reports import (
    get_report,
    update_delivery_status
)


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument("--report-id", required=True)
    parser.add_argument("--email", required=True)
    parser.add_argument("--url", required=True)

    parser.add_argument(
        "--type",
        choices=["website", "vibe"],
        default="website"
    )

    args = parser.parse_args()

    # STEP 1. Report 조회
    print("[STEP 1] Get report")

    report = get_report(args.report_id)

    assert report.get("storage_path"), "PDF not uploaded"

    print("[PASS] Report found")

    # STEP 2. Signed URL 생성
    print("\n[STEP 2] Create signed URL")

    download_url = create_download_url(
        report["storage_path"]
    )

    print("[PASS] Signed URL created")

    # STEP 3. 발송 상태 변경
    print("\n[STEP 3] Update delivery status")

    update_delivery_status(
        report_id=args.report_id,
        status="sending"
    )

    # STEP 4. 이메일 발송
    print("\n[STEP 4] Send email")

    try:

        result = send_report_email(
            email=args.email,
            website_url=args.url,
            audit_type=args.type,
            download_url=download_url
        )

        if result["status"] != "sent":
            raise RuntimeError("Email delivery failed")

    except Exception as e:

        update_delivery_status(
            report_id=args.report_id,
            status="failed",
            error=type(e).__name__
        )

        raise

    print("[PASS] Email sent")

    # STEP 5. 발송 결과 저장
    print("\n[STEP 5] Save delivery result")

    update_delivery_status(
        report_id=args.report_id,
        status="sent",
        message_id=result["message_id"]
    )

    # STEP 6. DB 검증
    print("\n[STEP 6] Validate delivery result")

    report = get_report(args.report_id)

    assert report["delivery_status"] == "sent"
    assert report["delivered_at"] is not None
    assert report["delivery_message_id"] == result["message_id"]

    print(json.dumps({
        "report_id": report["id"],
        "delivery_status": report["delivery_status"],
        "delivered_at": report["delivered_at"],
        "delivery_message_id": report["delivery_message_id"],
        "delivery_error": report["delivery_error"]
    }, ensure_ascii=False, indent=2))

    print("\n[PASS] All email delivery tests passed")


if __name__ == "__main__":
    main()