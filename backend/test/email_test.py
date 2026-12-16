import sys
import argparse
import json

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE_DIR))

from services.email import send_report_email
from services.storage import create_download_url
from database.reports import get_report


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

    print("[STEP 1] Get report")

    report = get_report(args.report_id)

    assert report.get("storage_path"), "PDF not uploaded"

    print("[PASS] Report found")

    print("\n[STEP 2] Create signed URL")

    download_url = create_download_url(
        report["storage_path"]
    )

    print("[PASS] Signed URL created")

    print("\n[STEP 3] Send email")

    result = send_report_email(
        email=args.email,
        website_url=args.url,
        audit_type=args.type,
        download_url=download_url
    )

    print(json.dumps(
        result,
        ensure_ascii=False,
        indent=2
    ))

    assert result["status"] == "sent"

    print("\n[PASS] Email test completed")


if __name__ == "__main__":
    main()