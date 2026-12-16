"""Functionality inspection test."""

import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(BASE_DIR))

import asyncio
import json

from services.browser import analyze_browser
from services.vibe.functionality import analyze_functionality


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
    link_count=10,
    internal_link_count=8,
    external_link_count=2,
    placeholder_link_count=0,
    button_count=5,
    disabled_button_count=0,
    input_count=2,
    form_count=1,
    interaction_tested=False,
    link_destinations_tested=False
):

    return {
        "functionality": {
            "link_count": link_count,

            "internal_link_count":
                internal_link_count,

            "external_link_count":
                external_link_count,

            "placeholder_link_count":
                placeholder_link_count,

            "button_count": button_count,

            "disabled_button_count":
                disabled_button_count,

            "input_count": input_count,

            "form_count": form_count,

            "interaction_tested":
                interaction_tested,

            "link_destinations_tested":
                link_destinations_tested
        }
    }


async def main():

    # TC-01. 실제 웹서비스 진단

    browser = await analyze_browser(
        TEST_URL,
        mobile=True
    )

    result = analyze_functionality(browser)

    print_result(
        "TC-01. Live Website",
        result
    )

    assert result["status"] == "partial"
    assert result["score"] is None

    # TC-02. 정상 HTML 요소

    result = analyze_functionality(
        create_browser()
    )

    print_result(
        "TC-02. Normal Elements",
        result
    )

    assert result["observed_score"] == 100
    assert result["score"] is None
    assert len(result["issues"]) == 0

    # TC-03. 임시 링크 1개

    result = analyze_functionality(
        create_browser(
            placeholder_link_count=1
        )
    )

    print_result(
        "TC-03. Placeholder Link",
        result
    )

    assert result["observed_score"] == 95
    assert len(result["issues"]) == 1

    # TC-04. 임시 링크 3개

    result = analyze_functionality(
        create_browser(
            placeholder_link_count=3
        )
    )

    print_result(
        "TC-04. Multiple Placeholder Links",
        result
    )

    assert result["observed_score"] == 85

    # TC-05. 최대 감점 확인

    result = analyze_functionality(
        create_browser(
            link_count=20,
            internal_link_count=18,
            placeholder_link_count=15
        )
    )

    print_result(
        "TC-05. Maximum Penalty",
        result
    )

    assert result["observed_score"] == 70

    # TC-06. 비활성화 버튼

    result = analyze_functionality(
        create_browser(
            disabled_button_count=3
        )
    )

    print_result(
        "TC-06. Disabled Buttons",
        result
    )

    assert result["observed_score"] == 100
    assert len(result["issues"]) == 0

    assert any(
        item["type"] == "disabled_buttons"
        for item in result["observations"]
    )

    # TC-07. 입력 요소

    result = analyze_functionality(
        create_browser(
            input_count=5,
            form_count=2
        )
    )

    print_result(
        "TC-07. Input Elements",
        result
    )

    assert result["observed_score"] == 100
    assert result["metrics"]["input_count"] == 5

    # TC-08. 인터랙션 요소가 없는 페이지

    result = analyze_functionality(
        create_browser(
            link_count=0,
            internal_link_count=0,
            external_link_count=0,
            button_count=0,
            input_count=0,
            form_count=0
        )
    )

    print_result(
        "TC-08. Static Page",
        result
    )

    assert result["observed_score"] == 100
    assert result["score"] is None

    # TC-09. 기능 미검증

    result = analyze_functionality(
        create_browser(
            interaction_tested=False,
            link_destinations_tested=False
        )
    )

    print_result(
        "TC-09. Interaction Not Tested",
        result
    )

    assert result["status"] == "partial"
    assert result["score"] is None
    assert len(result["limitations"]) == 3

    # TC-10. 미측정

    result = analyze_functionality({})

    print_result(
        "TC-10. Unmeasured",
        result
    )

    assert result["status"] == "unmeasured"
    assert result["score"] is None

    # TC-11. 불완전한 수집 데이터

    result = analyze_functionality({
        "functionality": {
            "link_count": 10
        }
    })

    print_result(
        "TC-11. Incomplete Data",
        result
    )

    assert result["status"] == "unmeasured"

    # TC-12. 실행 여부만 존재하는 경우

    result = analyze_functionality(
        create_browser(
            interaction_tested=True,
            link_destinations_tested=True
        )
    )

    print_result(
        "TC-12. Missing Execution Results",
        result
    )

    assert result["score"] is None
    assert result["status"] == "partial"

    print("\nAll functionality tests passed.")


if __name__ == "__main__":
    asyncio.run(main())