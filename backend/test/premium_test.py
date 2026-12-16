import sys
import asyncio
import copy

from pathlib import Path
from unittest.mock import patch, AsyncMock


BASE_DIR = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(BASE_DIR))

from services.premium import (
    generate_premium_report,
    sort_issues,
    merge_limitations,
)

def mock_master_prompt():

    return patch(
        "services.premium.generate_master_prompt",
        new_callable=AsyncMock,
        return_value={
            "title": "통합 개선 프롬프트",
            "prompt": "기존 기능을 유지하며 개선해 주세요."
        }
    )

def create_audit(audit_type="vibe"):

    scores = {
        "runtime": 100,
        "network": None,
        "functionality": None,
        "responsive": 100,
        "performance": 99,
        "security": 80
    }

    if audit_type == "website":

        scores = {
            "performance": 90,
            "accessibility": 90,
            "best-practices": 90,
            "seo": 90
        }

    return {
        "audit_id": "test-audit",
        "url": "https://example.com",
        "device": "mobile",
        "audit_type": audit_type,
        "status": "completed",
        "scores": scores,
        "browser": {},
        "pagespeed_scores": {}
    }


def create_free_report(audit_type="vibe"):

    if audit_type == "website":

        return {
            "audit_type": "website",
            "health_score": 90
        }

    return {
        "audit_type": "vibe",
        "health_score": None,
        "observed_health_score": 96,
        "coverage": 60,

        "measured_categories": [
            "runtime",
            "responsive",
            "performance",
            "security"
        ],

        "partial_categories": [
            "network",
            "functionality"
        ],

        "unmeasured_categories": [],

        "metrics": {
            "api_observed": False,
            "api_errors": None
        }
    }


def create_issue(priority):

    return {
        "category": "performance",
        "priority": priority,
        "title": f"Test Issue {priority}",
        "evidence": "테스트 진단 근거",
        "description": "성능 개선 필요",
        "business_impact": "사용성 저하 가능성",
        "solution": "리소스 최적화",
        "difficulty": "easy",
        "coding_prompt": "기존 UI를 유지하며 개선",
        "validation_steps": [
            "기존 기능 확인",
            "성능 개선 확인"
        ]
    }


def create_analysis():

    return {
        "summary": "테스트 종합 분석",

        "strengths": [
            "화면 구성 양호"
        ],

        "issues": [
            create_issue("P3"),
            create_issue("P1"),
            create_issue("P2")
        ],

        "quick_wins": [
            "리소스 최적화"
        ],

        "improvement_roadmap": [
            "주요 문제 개선",
            "개선 결과 확인"
        ],

        "limitations": [
            "초기 페이지 기준 분석"
        ]
    }


def create_vision():

    return {
        "summary": "테스트 Vision 분석",

        "strengths": [],

        "issues": [],

        "limitations": [
            "초기 페이지 기준 분석",
            "화면 외부 영역 미검증"
        ]
    }


def test_sort_issues():

    issues = [
        {"priority": "P3"},
        {"priority": "P1"},
        {"priority": "P2"}
    ]

    result = sort_issues(issues)

    assert [
        item["priority"]
        for item in result
    ] == ["P1", "P2", "P3"]

    print("[PASS] Priority sorting")


def test_merge_limitations():

    result = merge_limitations(
        ["A", "B"],
        ["B", "C"]
    )

    assert result == ["A", "B", "C"]

    print("[PASS] Limitations merging")


async def test_premium_success(audit_type):

    audit = create_audit(audit_type)

    free_report = create_free_report(audit_type)

    original_free = copy.deepcopy(free_report)

    with (
        patch(
            "services.premium.analyze_audit",
            new_callable=AsyncMock
        ) as analyzer,

        patch(
            "services.premium.analyze_vision",
            new_callable=AsyncMock
        ) as vision,

        mock_master_prompt() as master
    ):

        analyzer.return_value = create_analysis()

        vision.return_value = create_vision()

        result = await generate_premium_report(
            audit,
            "test-report",
            free_report
        )

        analyzer.assert_awaited_once_with(audit)

        vision.assert_awaited_once_with(
            audit["browser"],
            audit_type
        )

    premium = result["premium"]

    assert result["status"] == "completed"

    assert result["report_id"] == "test-report"

    assert result["audit_type"] == audit_type

    assert premium["scores"] == audit["scores"]

    assert premium["health_score"] == (
        free_report["health_score"]
    )

    assert result["premium"]["master_prompt"] is not None

    master.assert_awaited_once()

    assert premium["vision"] is not None

    assert premium["limitations"].count(
        "초기 페이지 기준 분석"
    ) == 1

    assert [
        issue["priority"]
        for issue in premium["issues"]
    ] == ["P1", "P2", "P3"]

    assert free_report == original_free

    if audit_type == "vibe":

        assert premium["health_score"] is None

        assert premium["observed_health_score"] == 96

        assert premium["coverage"] == 60

        assert premium["scores"]["network"] is None

        assert premium["metrics"]["api_errors"] is None

    print(
        f"[PASS] {audit_type} premium generation"
    )


async def test_vision_failure():

    with (
        patch(
            "services.premium.analyze_audit",
            new_callable=AsyncMock
        ) as analyzer,

        patch(
            "services.premium.analyze_vision",
            new_callable=AsyncMock
        ) as vision,
        
        mock_master_prompt() as master
    ):

        analyzer.return_value = create_analysis()

        vision.side_effect = RuntimeError(
            "Vision test error"
        )

        result = await generate_premium_report(
            create_audit(),
            "test-report",
            create_free_report()
        )

    assert result["status"] == "partial"

    assert result["premium"]["master_prompt"] is None

    master.assert_not_awaited()

    assert "vision" in result["errors"]

    assert result["premium"]["vision"] is None

    assert result["premium"]["master_prompt"] is None

    master.assert_not_awaited()

    print("[PASS] Vision failure handling")


async def test_analysis_failure():

    with (
        patch(
            "services.premium.analyze_audit",
            new_callable=AsyncMock
        ) as analyzer,

        patch(
            "services.premium.analyze_vision",
            new_callable=AsyncMock
       ) as vision,
        
        mock_master_prompt() as master
    ):

        analyzer.side_effect = RuntimeError(
            "Analyzer test error"
        )

        vision.return_value = create_vision()

        try:

            await generate_premium_report(
                create_audit(),
                "test-report",
                create_free_report()
            )

        except RuntimeError:

            print("[PASS] Analyzer failure handling")

            return

    raise AssertionError(
        "Analyzer failure was not handled"
    )


async def test_partial_audit():

    audit = create_audit()

    audit["status"] = "partial"

    with (
        patch(
            "services.premium.analyze_audit",
            new_callable=AsyncMock
        ) as analyzer,

        patch(
            "services.premium.analyze_vision",
            new_callable=AsyncMock
        ) as vision,

        mock_master_prompt() as master
    ):

        analyzer.return_value = create_analysis()

        vision.return_value = create_vision()

        result = await generate_premium_report(
            audit,
            "test-report",
            create_free_report()
        )

    assert result["status"] == "partial"

    print("[PASS] Partial audit handling")


async def main():

    test_sort_issues()

    test_merge_limitations()

    await test_premium_success("website")

    await test_premium_success("vibe")

    await test_vision_failure()

    await test_analysis_failure()

    await test_partial_audit()

    print("\nALL TESTS PASSED")


if __name__ == "__main__":

    asyncio.run(main())