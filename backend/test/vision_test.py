import sys
import json
import asyncio
import argparse

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(BASE_DIR))


from services.browser import analyze_browser

from services.vision import (
    analyze_vision,
    load_screenshot,
    prepare_vision_data,
)

from schemas.report import VisionAnalysis


def test_missing_screenshot():

    result = load_screenshot({})

    assert result is None

    print("[PASS] Missing screenshot")


def test_invalid_path():

    try:

        load_screenshot({
            "screenshot": {
                "filename": "../invalid.png"
            }
        })

    except ValueError:

        print("[PASS] Invalid path rejected")

        return

    raise AssertionError(
        "Invalid path was accepted"
    )


def test_schema():

    data = {
        "summary": "화면 개선이 필요합니다.",
        "strengths": [
            "주요 메뉴 구성이 명확함"
        ],
        "issues": [
            {
                "category": "layout",
                "priority": "P2",
                "title": "콘텐츠 배치 개선",
                "evidence": "화면 요소 간 여백 부족",
                "location": "메인 콘텐츠",
                "user_impact": "정보 확인이 어려울 수 있음",
                "as_is": "요소 간 여백이 좁음",
                "to_be": "일관된 여백 적용",
                "solution": "콘텐츠 간 여백 조정",
                "coding_prompt": "기존 UI를 유지하며 여백을 개선해 줘.",
                "validation_steps": [
                    "화면 요소 정렬 확인",
                    "모바일 화면 확인"
                ]
            }
        ],
        "limitations": [
            "초기 화면 기준 분석"
        ]
    }

    result = VisionAnalysis.model_validate(data)

    assert len(result.issues) == 1

    assert result.issues[0].as_is

    assert result.issues[0].to_be

    assert result.issues[0].validation_steps

    print("[PASS] Vision schema validation")


async def test_vision(args):

    mobile = args.device == "mobile"

    print("[TEST] URL:", args.url)

    print("[TEST] Type:", args.type)

    print("[TEST] Device:", args.device)

    browser = await analyze_browser(
        args.url,
        mobile=mobile
    )

    encoded = load_screenshot(browser)

    assert encoded is not None

    print("[PASS] Screenshot validation")

    context = prepare_vision_data(
        browser,
        args.type
    )

    print(
        json.dumps(
            context,
            ensure_ascii=False,
            indent=2
        )
    )

    print("[PASS] Vision context preparation")

    if not args.ai:

        print("[SKIP] AI analysis")

        return

    result = await analyze_vision(
        browser,
        args.type
    )

    assert result is not None

    validated = VisionAnalysis.model_validate(
        result
    )

    print("[PASS] AI response validation")

    for issue in validated.issues:

        assert issue.location

        assert issue.user_impact

        assert issue.as_is

        assert issue.to_be

        assert issue.coding_prompt

        assert 2 <= len(issue.validation_steps) <= 3

    assert len(validated.issues) <= 5

    assert validated.limitations

    print("[PASS] Premium Vision fields")

    print(
        json.dumps(
            validated.model_dump(),
            ensure_ascii=False,
            indent=2
        )
    )


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--url",
        default="https://zerofound.studio"
    )

    parser.add_argument(
        "--type",
        choices=["website", "vibe"],
        default="website"
    )

    parser.add_argument(
        "--device",
        choices=["mobile", "desktop"],
        default="mobile"
    )

    parser.add_argument(
        "--ai",
        action="store_true"
    )

    args = parser.parse_args()

    test_missing_screenshot()

    test_invalid_path()

    test_schema()

    asyncio.run(
        test_vision(args)
    )

    print("\nALL TESTS PASSED")