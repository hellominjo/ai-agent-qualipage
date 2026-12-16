"""QualiPage PDF generation test."""

import sys

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE_DIR))

import argparse
import asyncio
import json

from services.pdf import generate_pdf
from pypdf import PdfReader


RESULT_DIR = BASE_DIR / "test" / "results"


def find_latest_json(audit_type=None):

    pattern = (
        f"premium_{audit_type}_*.json"
        if audit_type
        else "premium_*.json"
    )

    files = list(
        RESULT_DIR.glob(pattern)
    )

    if not files:
        raise FileNotFoundError(
            "Premium JSON 파일을 찾을 수 없습니다."
        )

    return max(
        files,
        key=lambda file: file.stat().st_mtime
    )


async def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--file",
        type=str,
        default=None
    )

    parser.add_argument(
        "--type",
        choices=["website", "vibe"],
        default=None
    )

    args = parser.parse_args()

    input_path = (
        Path(args.file).resolve()
        if args.file
        else find_latest_json(args.type)
    )

    print("=" * 50)
    print("QualiPage PDF Generation Test")
    print("=" * 50)

    print("[INPUT]", input_path)

    with input_path.open(
        "r",
        encoding="utf-8"
    ) as file:

        data = json.load(file)

    # JSON 파일명에서 Report ID 추출
    if not data.get("report_id"):

        report_id = input_path.stem

        report_id = report_id.removeprefix(
            "premium_website_"
        )

        report_id = report_id.removeprefix(
            "premium_vibe_"
        )

        data["report_id"] = report_id

    print("[PASS] Premium JSON loaded")
    print("[REPORT ID]", data["report_id"])

    result = await generate_pdf(data)        

    assert result["status"] == "completed"

    print("[PASS] PDF generated")

    output_path = Path(result["path"])

    assert output_path.exists()

    print("[PASS] PDF file exists")

    assert result["size_bytes"] > 0

    print("[PASS] PDF file size validated")

    reader = PdfReader(output_path)

    assert 1 <= len(reader.pages) <= 15

    print("[PASS] Maximum page count validated")

    text = "\n".join(
        page.extract_text() or ""
        for page in reader.pages
    )

    assert "QualiPage" in text

    assert "AI 상세 분석 리포트" in text

    assert "종합 진단 결과" in text

    assert "상세 진단 결과" in text

    assert "주요 문제 및 해결 방법" in text

    assert "사용자 경험 개선 제안" in text

    assert "AI 프롬프트 가이드" in text

    assert "사이트 개선 로드맵" in text

    print("[PASS] Report sections validated")

    premium = (
        data.get("premium")
        or data.get("premium_report")
        or data
    )

    if premium.get("master_prompt"):
        assert "AI 통합 프롬프트" in text
        print("[PASS] Master Prompt validated")

    print()
    print("=" * 50)
    print("ALL TESTS PASSED")
    print("=" * 50)

    print("Filename:", result["filename"])
    print("Pages:", result["page_count"])
    print("Size:", result["size_bytes"], "bytes")
    print("Output:", result["path"])


if __name__ == "__main__":
    asyncio.run(main())