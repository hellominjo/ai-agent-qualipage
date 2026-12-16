"""Runtime stability inspection test."""

import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(BASE_DIR))

import asyncio
import json

from services.browser import analyze_browser
from services.vibe.runtime import analyze_runtime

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


async def main():

    # TC-01. 실제 웹서비스 진단

    browser = await analyze_browser(
        TEST_URL,
        mobile=True
    )

    result = analyze_runtime(browser)

    print_result(
        "TC-01. Live Website",
        result
    )

    assert result["status"] == "measured"

    # TC-02. 정상 상태

    result = analyze_runtime({
        "page_errors": [],
        "console_errors": [],
        "status_code": 200
    })

    print_result(
        "TC-02. Normal Runtime",
        result
    )

    assert result["score"] == 100

    # TC-03. JavaScript 실행 오류

    result = analyze_runtime({
        "page_errors": [
            "ReferenceError: user is not defined"
        ],
        "console_errors": [],
        "status_code": 200
    })

    print_result(
        "TC-03. JavaScript Error",
        result
    )

    assert result["score"] == 80

    # TC-04. Console 오류

    result = analyze_runtime({
        "page_errors": [],
        "console_errors": [
            "Failed to load resource"
        ],
        "status_code": 200
    })

    print_result(
        "TC-04. Console Error",
        result
    )

    assert result["score"] == 95

    # TC-05. 중복 오류

    result = analyze_runtime({
        "page_errors": [
            "ReferenceError",
            "ReferenceError"
        ],
        "console_errors": [
            "ReferenceError"
        ],
        "status_code": 200
    })

    print_result(
        "TC-05. Duplicate Errors",
        result
    )

    assert result["score"] == 80

    # TC-06. HTTP 404

    result = analyze_runtime({
        "page_errors": [],
        "console_errors": [],
        "status_code": 404
    })

    print_result(
        "TC-06. HTTP 404",
        result
    )

    assert result["score"] == 60

    # TC-07. HTTP 500

    result = analyze_runtime({
        "page_errors": [],
        "console_errors": [],
        "status_code": 500
    })

    print_result(
        "TC-07. HTTP 500",
        result
    )

    assert result["score"] == 40

    # TC-08. 미측정 상태

    result = analyze_runtime({})

    print_result(
        "TC-08. Unmeasured",
        result
    )

    assert result["score"] is None
    assert result["status"] == "unmeasured"

    # TC-09. 최저 점수 검증

    result = analyze_runtime({
        "page_errors": [
            f"Runtime Error {i}"
            for i in range(10)
        ],
        "console_errors": [],
        "status_code": 500
    })

    print_result(
        "TC-09. Minimum Score",
        result
    )

    assert result["score"] == 0

    print("\nAll runtime tests passed.")


if __name__ == "__main__":
    asyncio.run(main())