import sys
import json

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(BASE_DIR))

from schemas.report import (
    AuditIssue,
    AIAnalysis,
)

from pydantic import ValidationError


def create_issue():

    return {
        "category": "performance",
        "priority": "P2",
        "title": "이미지 최적화",
        "evidence": "이미지 리소스 최적화 필요",
        "description": "이미지 로딩 성능 개선 필요",
        "business_impact": "사용자 이탈 가능성",
        "solution": "이미지 압축 적용",
        "difficulty": "easy",
        "coding_prompt": (
            "기존 UI를 유지하면서 "
            "이미지 로딩을 최적화해 줘."
        ),
    }


def test_legacy_issue():

    result = AuditIssue.model_validate(
        create_issue()
    )

    assert result.root_cause is None
    assert result.user_impact is None
    assert result.solution_steps == []
    assert result.validation_steps == []

    print("[PASS] Legacy issue compatibility")


def test_premium_issue():

    data = create_issue()

    data.update({
        "root_cause": (
            "이미지 압축이 충분하지 않을 가능성"
        ),
        "user_impact": (
            "페이지 로딩 시간이 길어질 수 있음"
        ),
        "solution_steps": [
            "이미지 용량 확인",
            "WebP 변환 검토",
            "지연 로딩 적용",
        ],
        "validation_steps": [
            "이미지 용량 비교",
            "모바일 화면 확인",
        ],
    })

    result = AuditIssue.model_validate(data)

    assert result.root_cause is not None

    assert len(result.solution_steps) == 3

    assert len(result.validation_steps) == 2

    print("[PASS] Premium issue validation")

    return result


def test_invalid_priority():

    data = create_issue()

    data["priority"] = "P5"

    try:

        AuditIssue.model_validate(data)

    except ValidationError:

        print("[PASS] Invalid priority rejected")

        return

    raise AssertionError(
        "Invalid priority was accepted"
    )


def test_ai_analysis():

    issue = test_premium_issue()

    data = {
        "summary": "일부 성능 개선이 필요합니다.",
        "strengths": [
            "모바일 화면 표시 양호"
        ],
        "issues": [
            issue.model_dump()
        ],
        "quick_wins": [
            "이미지 용량 최적화"
        ],
        "improvement_roadmap": [
            "성능 개선",
            "기존 기능 확인",
        ],
        "limitations": [
            "초기 페이지 기준 진단",
            "로그인 이후 기능 미검증",
        ],
    }

    result = AIAnalysis.model_validate(data)

    assert len(result.issues) == 1

    assert len(result.limitations) == 2

    print("[PASS] AIAnalysis validation")

    print(
        json.dumps(
            result.model_dump(),
            ensure_ascii=False,
            indent=2,
        )
    )


def test_json_schema():

    schema = AIAnalysis.model_json_schema()

    properties = schema["properties"]

    assert "limitations" in properties

    issue_properties = schema[
        "$defs"
    ]["AuditIssue"]["properties"]

    for field in [
        "root_cause",
        "user_impact",
        "solution_steps",
        "validation_steps",
    ]:

        assert field in issue_properties

    print("[PASS] JSON schema generation")


if __name__ == "__main__":

    test_legacy_issue()

    test_invalid_priority()

    test_ai_analysis()

    test_json_schema()

    print("\nALL TESTS PASSED")