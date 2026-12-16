"""Responsive layout inspection test."""

import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(BASE_DIR))

import asyncio
import json

from services.browser import analyze_browser
from services.vibe.responsive import analyze_responsive


TEST_URL = "https://ai-careerhunter.vercel.app/"


def print_result(title, result):

    print(f"\n{'=' * 60}")
    print(title)
    print("=" * 60)

    print(json.dumps(
        result,
        ensure_ascii=False,
        indent=2
    ))


def create_browser(
    device="mobile",
    viewport_width=390,
    viewport_height=844,
    document_width=390,
    viewport="width=device-width, initial-scale=1",
    overflow_element_count=0,
    overflow_elements=None
):

    return {
        "device": device,

        "metadata": {
            "viewport": viewport
        },

        "responsive": {
            "viewport_width": viewport_width,

            "viewport_height": viewport_height,

            "document_width": document_width,

            "horizontal_overflow": (
                document_width > viewport_width
            ),

            "overflow_element_count":
                overflow_element_count,

            "overflow_elements":
                overflow_elements or []
        }
    }


async def main():

    # TC-01. 실제 모바일 웹서비스

    browser = await analyze_browser(
        TEST_URL,
        mobile=True
    )

    result = analyze_responsive(browser)

    print_result(
        "TC-01. Live Mobile Website",
        result
    )

    assert result["status"] == "measured"
    assert result["metrics"]["device"] == "mobile"

    # TC-02. 실제 데스크톱 웹서비스

    browser = await analyze_browser(
        TEST_URL,
        mobile=False
    )

    result = analyze_responsive(browser)

    print_result(
        "TC-02. Live Desktop Website",
        result
    )

    assert result["status"] == "measured"
    assert result["metrics"]["device"] == "desktop"

    # TC-03. 정상 모바일 화면

    result = analyze_responsive(
        create_browser()
    )

    print_result(
        "TC-03. Normal Mobile Layout",
        result
    )

    assert result["score"] == 100
    assert len(result["issues"]) == 0

    # TC-04. Viewport 미설정

    result = analyze_responsive(
        create_browser(
            viewport=None
        )
    )

    print_result(
        "TC-04. Missing Viewport",
        result
    )

    assert result["score"] == 80

    # TC-05. 가로 화면 넘침

    result = analyze_responsive(
        create_browser(
            document_width=400
        )
    )

    print_result(
        "TC-05. Horizontal Overflow",
        result
    )

    assert result["score"] == 70
    assert result["metrics"]["overflow_pixels"] == 10

    # TC-06. 화면 너비 10% 이상 초과

    result = analyze_responsive(
        create_browser(
            document_width=450
        )
    )

    print_result(
        "TC-06. Moderate Overflow",
        result
    )

    assert result["score"] == 60

    # TC-07. 화면 너비 25% 이상 초과

    result = analyze_responsive(
        create_browser(
            document_width=600
        )
    )

    print_result(
        "TC-07. Severe Overflow",
        result
    )

    assert result["score"] == 50

    # TC-08. 화면 밖 요소만 존재

    result = analyze_responsive(
        create_browser(
            overflow_element_count=3,
            overflow_elements=[
                {
                    "tag": "div",
                    "width": 300,
                    "right": 700
                }
            ]
        )
    )

    print_result(
        "TC-08. Offscreen Elements",
        result
    )

    assert result["score"] == 100
    assert len(result["issues"]) == 0
    assert len(result["observations"]) == 1

    # TC-09. 정상 데스크톱 화면

    result = analyze_responsive(
        create_browser(
            device="desktop",
            viewport_width=1440,
            viewport_height=900,
            document_width=1440,
            viewport=None
        )
    )

    print_result(
        "TC-09. Normal Desktop Layout",
        result
    )

    assert result["score"] == 100

    # TC-10. 복합 오류

    result = analyze_responsive(
        create_browser(
            viewport=None,
            document_width=600
        )
    )

    print_result(
        "TC-10. Multiple Layout Issues",
        result
    )

    assert result["score"] == 30
    assert len(result["issues"]) == 2

    # TC-11. 미측정

    result = analyze_responsive({})

    print_result(
        "TC-11. Unmeasured",
        result
    )

    assert result["score"] is None
    assert result["status"] == "unmeasured"

    # TC-12. Viewport 데이터 수집 실패

    browser = create_browser()

    browser["metadata"] = {}

    result = analyze_responsive(browser)

    print_result(
        "TC-12. Partial Measurement",
        result
    )

    assert result["score"] is None
    assert result["status"] == "partial"

    # TC-13. 잘못된 화면 너비

    result = analyze_responsive(
        create_browser(
            viewport_width=0
        )
    )

    print_result(
        "TC-13. Invalid Viewport Width",
        result
    )

    assert result["score"] is None
    assert result["status"] == "unmeasured"

    print("\nAll responsive tests passed.")


if __name__ == "__main__":
    asyncio.run(main())