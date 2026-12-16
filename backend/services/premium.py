
"""Premium report orchestration."""

import asyncio

from pathlib import Path
from datetime import datetime, timezone

from schemas.report import AIAnalysis, VisionAnalysis

from services.analyzer import analyze_audit
from services.vision import analyze_vision
from services.vision_box import generate_vision_box
from services.master import generate_master_prompt
from services.storage import (
    STORAGE_MODE,
    upload_annotation,
    download_screenshot,
)

from collections.abc import Callable, Awaitable

from database.audits import get_audit
from database.reports import (
    get_report,
    claim_premium_report,
    save_premium_report,
    fail_premium_report,
)

BASE_DIR = Path(__file__).resolve().parents[1]

PRIORITY_ORDER = {
    "P1": 0,
    "P2": 1,
    "P3": 2,
}

MAX_VISION_ISSUES = 3
MAX_MASTER_PROMPT_LENGTH = 1000


# ==========================================
# Common Utilities
# ==========================================

def sort_issues(issues: list) -> list:

    return sorted(
        issues,
        key=lambda issue: PRIORITY_ORDER.get(
            issue.get("priority"), 3
        )
    )


def merge_limitations(*groups) -> list:

    limitations = []

    for group in groups:
        for item in group or []:
            if item and item not in limitations:
                limitations.append(item)

    return limitations


def get_screenshot_filename(
    browser: dict
) -> str | None:

    screenshot = browser.get("screenshot")

    if isinstance(screenshot, dict):
        screenshot = screenshot.get("filename")

    if isinstance(screenshot, str) and screenshot:
        return screenshot

    return None


# ==========================================
# Diagnostic Data
# ==========================================

def prepare_diagnostic_data(
    audit: dict,
    free_report: dict
) -> dict:

    return {
        "scores": audit.get("scores") or {},
        "health_score": free_report.get("health_score"),
        "observed_health_score": free_report.get(
            "observed_health_score"
        ),
        "coverage": free_report.get("coverage"),
        "measured_categories": free_report.get(
            "measured_categories", []
        ),
        "partial_categories": free_report.get(
            "partial_categories", []
        ),
        "unmeasured_categories": free_report.get(
            "unmeasured_categories", []
        ),
        "categories": free_report.get("categories", {}),
        "metrics": free_report.get("metrics", {}),
        "pagespeed_scores": audit.get("pagespeed_scores", {}),
    }


# ==========================================
# Input Validation
# ==========================================

def validate_premium_input(
    audit: dict,
    free_report: dict
):

    audit_type = audit.get("audit_type", "website")

    if audit_type not in ("website", "vibe"):
        raise ValueError("지원하지 않는 진단 유형입니다.")

    if audit.get("status") == "failed":
        raise ValueError("실패한 진단은 분석할 수 없습니다.")

    if not isinstance(free_report, dict):
        raise ValueError("무료 리포트 데이터가 없습니다.")

    free_audit_type = free_report.get(
        "audit_type", audit_type
    )

    if free_audit_type != audit_type:
        raise ValueError("진단 유형이 일치하지 않습니다.")


# ==========================================
# AI Analysis
# ==========================================

async def run_ai_analysis(
    audit: dict,
    browser: dict,
    audit_type: str
) -> tuple:

    print("[PREMIUM] AI analysis started")

    analysis_result, vision_result = await asyncio.gather(
        analyze_audit(audit),
        analyze_vision(browser, audit_type),
        return_exceptions=True
    )

    errors = []

    # Analyzer 결과 검증
    if (
        isinstance(vision_result, Exception)
        or vision_result is None
    ):
        errors.append("vision")

        print(
            "[PREMIUM] Vision analysis failed:",
            repr(vision_result),
            flush=True
        )

    try:
        analysis = AIAnalysis.model_validate(
            analysis_result
        ).model_dump()

    except Exception as exc:
        raise RuntimeError(
            "AI 분석 결과 형식이 올바르지 않습니다."
        ) from exc

    # Vision 결과 검증
    vision = None

    if (
        isinstance(vision_result, Exception)
        or vision_result is None
    ):
        errors.append("vision")

    else:
        try:
            vision = VisionAnalysis.model_validate(
                vision_result
            ).model_dump()

        except Exception as exc:
            errors.append("vision")

            print(
                "[PREMIUM] Vision validation failed:",
                type(exc).__name__
            )

    print("[PREMIUM] AI analysis completed")

    return analysis, vision, errors


# ==========================================
# Vision Result
# ==========================================

async def prepare_vision_result(
    browser: dict,
    vision: dict | None,
    screenshot_storage_path: str | None = None
) -> dict | None:

    if vision is None:
        return None

    # 중요도 순 정렬 및 최대 3개 제한
    vision["issues"] = sort_issues(
        vision.get("issues", [])
    )[:MAX_VISION_ISSUES]

    vision["annotation"] = None

    # 개선 사항이 없으면 이미지 표시 생략
    if not vision["issues"]:
        return vision

    screenshot_filename = get_screenshot_filename(
        browser
    )

    if not screenshot_filename:

        vision["limitations"] = merge_limitations(
            vision.get("limitations", []),
            ["원본 스크린샷을 찾을 수 없어 개선 영역을 표시하지 못했습니다."]
        )

        return vision

    # Vision Box 이미지 생성
    try:

        print(
            "[PREMIUM] Vision Box started",
            flush=True
        )

        annotation = await asyncio.to_thread(
            generate_vision_box,
            filename=screenshot_filename,
            issues=vision["issues"],
        )

        vision["annotation"] = annotation

        # Annotation 생성 결과 - 로그 추가
        if annotation.get("annotated_filename"):

            print(
                f"[ANNOTATION] Created: "
                f"{annotation['annotated_filename']}",
                flush=True
            )

        else:

            print(
                "[ANNOTATION] Not created: No valid bounding boxes",
                flush=True
            )

            print(
                f"[ANNOTATION] Skipped: {annotation.get('skipped')}",
                flush=True
            )

        annotated_filename = annotation.get(
            "annotated_filename"
        )

        # Annotation Storage
        if annotated_filename:

            annotation_path = (
                BASE_DIR
                / "storage"
                / "annotations"
                / annotated_filename
            )

            print(
                f"[ANNOTATION] Local path: {annotation_path}",
                flush=True
            )

            if STORAGE_MODE == "supabase":

                if not screenshot_storage_path:
                    raise ValueError(
                        "Screenshot storage path is missing"
                    )

                annotation["storage_path"] = await upload_annotation(
                    screenshot_storage_path=screenshot_storage_path,
                    annotated_filename=annotation["annotated_filename"]
                )
                
                print(
                    "[ANNOTATION] Uploaded:",
                    annotation["storage_path"],
                    flush=True
                )

            else:

                annotation["storage_path"] = (
                    annotation_path.relative_to(
                        BASE_DIR
                    ).as_posix()
                )

        if annotation.get("skipped"):

            vision["limitations"] = merge_limitations(
                vision.get("limitations", []),
                ["일부 개선 항목은 위치를 특정하기 어려워 이미지에 표시하지 않았습니다."]
            )

        print(
            "[PREMIUM] Vision Box completed:",
            annotation.get("annotated_count", 0),
            flush=True
        )

    except Exception as exc:

        vision["limitations"] = merge_limitations(
            vision.get("limitations", []),
            ["개선 영역 표시 이미지를 생성하지 못해 텍스트로 개선 방향을 제공합니다."]
        )

        print(
            "[PREMIUM] Vision Box failed:",
            type(exc).__name__,
            str(exc),
            flush=True
        )

        # Supabase 업로드 실패를 정상 완료로 처리하지 않음
        if STORAGE_MODE == "supabase":
            raise

    return vision


# ==========================================
# Premium Data
# ==========================================

def build_premium_data(
    audit: dict,
    free_report: dict,
    analysis: dict,
    vision: dict | None
) -> dict:

    audit_type = audit.get("audit_type", "website")

    diagnostic = prepare_diagnostic_data(
        audit,
        free_report
    )

    system_limitations = []

    if audit.get("status") != "completed":
        system_limitations.append(
            "일부 진단 데이터가 수집되지 않았습니다."
        )

    if vision is None:
        system_limitations.append(
            "이미지 기반 UX 분석 결과를 제공할 수 없습니다."
        )

    if audit_type == "vibe":
        system_limitations.append(
            "초기 화면 기준 진단이며 로그인 이후 화면과 "
            "실제 사용자 기능 실행은 검증하지 않았습니다."
        )

    return {
        "schema_version": "1.0",
        "audit_type": audit_type,
        "summary": analysis["summary"],

        **diagnostic,

        "strengths": analysis["strengths"],
        "issues": sort_issues(analysis["issues"]),
        "quick_wins": analysis["quick_wins"],
        "improvement_roadmap": analysis["improvement_roadmap"],
        "vision": vision,

        "limitations": merge_limitations(
            analysis.get("limitations", []),
            vision.get("limitations", []) if vision else [],
            system_limitations
        ),

        "master_prompt": None
    }


# ==========================================
# Master Prompt
# ==========================================

async def attach_master_prompt(
    premium_report: dict,
    errors: list
):

    try:

        print("[PREMIUM] Master Prompt started")

        master_prompt = await generate_master_prompt(
            premium_report
        )

        prompt = master_prompt.get("prompt")

        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("Master Prompt 내용이 없습니다.")

        if len(prompt) > MAX_MASTER_PROMPT_LENGTH:
            raise ValueError("Master Prompt 길이 초과")

        premium_report["master_prompt"] = master_prompt

        print("[PREMIUM] Master Prompt completed")

    except Exception as exc:

        errors.append("master_prompt")

        print(
            "[PREMIUM] Master Prompt failed:",
            type(exc).__name__
        )


# ==========================================
# Premium Report Generation
# ==========================================

async def generate_premium_report(
    audit: dict,
    report_id: str,
    free_report: dict,
    on_progress: Callable[[int], Awaitable[None]] | None = None,
    screenshot_storage_path: str | None = None,
) -> dict:

    audit_type = audit.get("audit_type", "website")
    browser = audit.get("browser") or {}

    # Screenshot 복원
    if STORAGE_MODE == "supabase":

        screenshot_filename = get_screenshot_filename(
            browser
        )

        if not screenshot_storage_path:
            raise ValueError(
                "Screenshot storage path is missing"
            )

        if not screenshot_filename:
            raise ValueError(
                "Screenshot filename is missing"
            )

        await download_screenshot(
            storage_path=screenshot_storage_path,
            filename=screenshot_filename
        )

    # 1. 입력 데이터 검증
    validate_premium_input(audit, free_report)

    audit_type = audit.get("audit_type", "website")
    browser = audit.get("browser") or {}

    # 2. AI 분석 : Analyzer + Vision
    analysis, vision, errors = await run_ai_analysis(
        audit,
        browser,
        audit_type
    )

    # 주문 진행 상태 STEP 3 업데이트
    if on_progress is not None:
        await on_progress(3)

    # 3. Vision Box : 결과 및 이미지 처리
    vision = await prepare_vision_result(
        browser,
        vision,
        screenshot_storage_path=screenshot_storage_path
    )

    # 4. Premium Report : 데이터 통합
    premium_report = build_premium_data(
        audit,
        free_report,
        analysis,
        vision
    )

    # 5. Master Prompt 생성
    if not errors and audit.get("status") == "completed":

        await attach_master_prompt(
            premium_report,
            errors
        )

    # 6. 생성 상태 결정
    status = (
        "partial"
        if errors or audit.get("status") != "completed"
        else "completed"
    )

    # 7. 최종 결과 반환
    return {
        "report_id": report_id,
        "audit_id": audit["audit_id"],
        "url": audit["url"],
        "device": audit["device"],
        "audit_type": audit_type,
        "status": status,
        "generated_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "premium": premium_report,
        "errors": errors
    }


# ==========================================
# Premium Report Process
# ==========================================

async def process_premium_report(
    report_id: str,
    on_progress: Callable[[int], Awaitable[None]] | None = None,
):
    
    # 1. 기존 리포트 조회
    report = await asyncio.to_thread(
        get_report,
        report_id
    )

    if report is None:
        raise ValueError("리포트를 찾을 수 없습니다.")

    # 2. 생성 상태 확인
    premium_status = report.get("premium_status")

    if premium_status == "completed":
        print("[PREMIUM] Already completed")
        return report

    if premium_status == "generating":
        print("[PREMIUM] Already generating")
        return report

    if premium_status != "queued":
        raise ValueError(
            "Premium 생성 대기 상태가 아닙니다."
        )

    # 3. 생성 권한 확보
    claimed = await claim_premium_report(report_id)

    if claimed is None:
        print("[PREMIUM] Already claimed")
        return await asyncio.to_thread(
            get_report,
            report_id
        )

    try:

        # 4. 기존 Audit 조회
        audit_record = await get_audit(
            claimed["audit_id"]
        )

        if audit_record is None:
            raise ValueError(
                "기존 진단 데이터를 찾을 수 없습니다."
            )

        audit = audit_record.get("raw_data")

        if not isinstance(audit, dict):
            raise ValueError(
                "진단 원본 데이터가 없습니다."
            )

        # 5. 무료 리포트 조회
        free_report = claimed.get("free_report")

        if not isinstance(free_report, dict):
            raise ValueError(
                "무료 리포트 데이터가 없습니다."
            )

        # 6. Premium 리포트 생성
        result = await generate_premium_report(
            audit,
            report_id,
            free_report,
            on_progress=on_progress,
            screenshot_storage_path=audit_record.get(
                "screenshot_path"
            ),
        )

        # 7. Supabase 저장
        saved = await save_premium_report(result)

        print(
            "[PREMIUM] Saved:",
            saved["premium_status"]
        )

        return saved

    except Exception as exc:

        print(
            "[PREMIUM] Process failed:",
            type(exc).__name__
        )

        await fail_premium_report(
            report_id,
            [
                f"generation_failed:{type(exc).__name__}"
            ]
        )

        raise
