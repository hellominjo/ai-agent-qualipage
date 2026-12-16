"""Security and deployment inspection test."""

import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(BASE_DIR))

import asyncio
import json

from services.browser import analyze_browser
from services.vibe.security import analyze_security


TEST_URL = "https://ai-careerhunter.vercel.app/"


DEFAULT_HEADERS = {
    "content-security-policy": True,
    "strict-transport-security": True,
    "x-content-type-options": True,
    "x-frame-options": True,
    "referrer-policy": True,
    "permissions-policy": True
}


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
    https=True,
    headers_observed=True,
    headers=None,
    mixed_content_count=0,
    mixed_content=None
):

    return {
        "security": {
            "https": https,

            "headers_observed":
                headers_observed,

            "headers": (
                DEFAULT_HEADERS.copy()
                if headers is None
                else headers
            ),

            "mixed_content_count":
                mixed_content_count,

            "mixed_content":
                mixed_content or []
        }
    }


async def main():

    # TC-01. 실제 웹서비스 진단

    browser = await analyze_browser(
        TEST_URL,
        mobile=True
    )

    result = analyze_security(browser)

    print_result(
        "TC-01. Live Website",
        result
    )

    assert result["status"] in (
        "measured",
        "partial"
    )

    # TC-02. 정상 기본 보안 설정

    result = analyze_security(
        create_browser()
    )

    print_result(
        "TC-02. Normal Security Settings",
        result
    )

    assert result["score"] == 100
    assert len(result["issues"]) == 0

    # TC-03. HTTPS 미사용

    result = analyze_security(
        create_browser(
            https=False
        )
    )

    print_result(
        "TC-03. Missing HTTPS",
        result
    )

    assert result["score"] == 60

    # TC-04. Mixed Content

    result = analyze_security(
        create_browser(
            mixed_content_count=1,
            mixed_content=[{
                "url": "http://example.com/image.png",
                "resource_type": "image"
            }]
        )
    )

    print_result(
        "TC-04. Mixed Content",
        result
    )

    assert result["score"] == 80

    # TC-05. CSP 미설정

    headers = DEFAULT_HEADERS.copy()

    headers["content-security-policy"] = False

    result = analyze_security(
        create_browser(
            headers=headers
        )
    )

    print_result(
        "TC-05. Missing CSP",
        result
    )

    assert result["score"] == 90

    # TC-06. HSTS 미설정

    headers = DEFAULT_HEADERS.copy()

    headers["strict-transport-security"] = False

    result = analyze_security(
        create_browser(
            headers=headers
        )
    )

    print_result(
        "TC-06. Missing HSTS",
        result
    )

    assert result["score"] == 90

    # TC-07. 모든 보안 헤더 미설정

    headers = {
        key: False
        for key in DEFAULT_HEADERS
    }

    result = analyze_security(
        create_browser(
            headers=headers
        )
    )

    print_result(
        "TC-07. Missing All Security Headers",
        result
    )

    assert result["score"] == 60

    assert (
        result["metrics"]["missing_header_count"]
        == 6
    )

    # TC-08. Frame Options 미설정
    # CSP 존재 시 감점 보류

    headers = DEFAULT_HEADERS.copy()

    headers["x-frame-options"] = False

    result = analyze_security(
        create_browser(
            headers=headers
        )
    )

    print_result(
        "TC-08. Missing Frame Options",
        result
    )

    assert result["score"] == 100

    # TC-09. CSP 및 Frame Options 미설정

    headers = DEFAULT_HEADERS.copy()

    headers["content-security-policy"] = False
    headers["x-frame-options"] = False

    result = analyze_security(
        create_browser(
            headers=headers
        )
    )

    print_result(
        "TC-09. Missing Frame Protection Headers",
        result
    )

    assert result["score"] == 85

    # TC-10. 보안 헤더 수집 실패

    result = analyze_security(
        create_browser(
            headers_observed=False,
            headers={}
        )
    )

    print_result(
        "TC-10. Headers Not Observed",
        result
    )

    assert result["score"] is None
    assert result["status"] == "partial"

    # TC-11. 일부 헤더 데이터 미수집

    headers = DEFAULT_HEADERS.copy()

    del headers["content-security-policy"]

    result = analyze_security(
        create_browser(
            headers=headers
        )
    )

    print_result(
        "TC-11. Incomplete Header Data",
        result
    )

    assert result["score"] is None
    assert result["status"] == "partial"

    # TC-12. 미측정

    result = analyze_security({})

    print_result(
        "TC-12. Unmeasured",
        result
    )

    assert result["score"] is None
    assert result["status"] == "unmeasured"

    # TC-13. 복합 보안 설정 문제

    headers = {
        key: False
        for key in DEFAULT_HEADERS
    }

    result = analyze_security(
        create_browser(
            headers=headers,
            mixed_content_count=3
        )
    )

    print_result(
        "TC-13. Multiple Security Issues",
        result
    )

    assert result["score"] == 40

    # TC-14. HTTP 환경 및 HSTS 미설정

    headers = DEFAULT_HEADERS.copy()

    headers["strict-transport-security"] = False

    result = analyze_security(
        create_browser(
            https=False,
            headers=headers
        )
    )

    print_result(
        "TC-14. HTTP Without HSTS",
        result
    )

    assert result["score"] == 60

    print("\nAll security tests passed.")


if __name__ == "__main__":
    asyncio.run(main())