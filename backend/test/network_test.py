"""API and network inspection test."""

import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(BASE_DIR))

import asyncio
import json

from services.browser import analyze_browser
from services.vibe.network import analyze_network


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
    observed=True,
    request_count=1,
    success_count=1,
    pending_count=0,
    response_time=300,
    network_errors=None,
    failed_requests=None
):

    return {
        "api": {
            "observed": observed,
            "request_count": request_count,
            "success_count": success_count,
            "pending_count": pending_count,
            "average_response_time_ms":
                response_time
        },
        "network_errors": network_errors or [],
        "failed_requests": failed_requests or []
    }


async def main():

    # TC-01. 실제 웹서비스 진단

    browser = await analyze_browser(
        TEST_URL,
        mobile=True
    )

    result = analyze_network(browser)

    print_result(
        "TC-01. Live Website",
        result
    )

    assert result["status"] in (
        "measured",
        "partial"
    )

    # TC-02. 정상 API

    result = analyze_network(
        create_browser()
    )

    print_result(
        "TC-02. Normal API",
        result
    )

    assert result["score"] == 100

    # TC-03. API HTTP 500

    result = analyze_network(
        create_browser(
            success_count=0,
            network_errors=[{
                "url": "https://example.com/api/jobs",
                "status": 500,
                "method": "GET",
                "resource_type": "fetch"
            }]
        )
    )

    print_result(
        "TC-03. API HTTP 500",
        result
    )

    assert result["score"] == 75

    # TC-04. API HTTP 404

    result = analyze_network(
        create_browser(
            success_count=0,
            network_errors=[{
                "url": "https://example.com/api/jobs",
                "status": 404,
                "method": "GET",
                "resource_type": "xhr"
            }]
        )
    )

    print_result(
        "TC-04. API HTTP 404",
        result
    )

    assert result["score"] == 85

    # TC-05. API Connection Failure

    result = analyze_network(
        create_browser(
            success_count=0,
            response_time=None,
            failed_requests=[{
                "url": "https://example.com/api/jobs",
                "method": "GET",
                "resource_type": "fetch",
                "error": "net::ERR_CONNECTION_REFUSED"
            }]
        )
    )

    print_result(
        "TC-05. API Connection Failure",
        result
    )

    assert result["score"] == 80

    # TC-06. Resource Error

    result = analyze_network(
        create_browser(
            network_errors=[{
                "url": "https://example.com/logo.png",
                "status": 404,
                "method": "GET",
                "resource_type": "image"
            }]
        )
    )

    print_result(
        "TC-06. Resource Error",
        result
    )

    assert result["score"] == 95

    # TC-07. Slow API

    result = analyze_network(
        create_browser(
            response_time=3500
        )
    )

    print_result(
        "TC-07. Slow API",
        result
    )

    assert result["score"] == 80

    # TC-08. No API Observed

    result = analyze_network(
        create_browser(
            observed=False,
            request_count=0,
            success_count=0,
            response_time=None
        )
    )

    print_result(
        "TC-08. No API Observed",
        result
    )

    assert result["score"] is None
    assert result["status"] == "partial"
    assert result["metrics"]["api_error_count"] is None

    # TC-09. Pending API

    result = analyze_network(
        create_browser(
            request_count=2,
            success_count=1,
            pending_count=1
        )
    )

    print_result(
        "TC-09. Pending API",
        result
    )

    assert result["score"] is None
    assert result["status"] == "partial"

    # TC-10. Duplicate Errors

    error = {
        "url": "https://example.com/api/jobs",
        "status": 500,
        "method": "GET",
        "resource_type": "fetch"
    }

    result = analyze_network(
        create_browser(
            request_count=2,
            success_count=0,
            network_errors=[error, error]
        )
    )

    print_result(
        "TC-10. Duplicate Errors",
        result
    )

    assert result["score"] == 75

    # TC-11. Aborted Request

    result = analyze_network(
        create_browser(
            request_count=2,
            success_count=1,
            failed_requests=[{
                "url": "https://example.com/api/jobs",
                "method": "GET",
                "resource_type": "fetch",
                "error": "net::ERR_ABORTED"
            }]
        )
    )

    print_result(
        "TC-11. Aborted Request",
        result
    )

    assert result["score"] == 100

    # TC-12. Unmeasured

    result = analyze_network({})

    print_result(
        "TC-12. Unmeasured",
        result
    )

    assert result["score"] is None
    assert result["status"] == "unmeasured"

    print("\nAll network tests passed.")


if __name__ == "__main__":
    asyncio.run(main())