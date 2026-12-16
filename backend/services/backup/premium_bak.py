"""Premium report generation."""

import asyncio

from datetime import datetime, timezone

from services.analyzer import analyze_audit
from services.vision import analyze_vision

from database.audits import get_audit

from services.master import generate_master_prompt
from services.vision_box import generate_vision_box

from database.reports import (
    get_report,
    claim_premium_report,
    save_premium_report,
    fail_premium_report,
)

PRIORITY_ORDER = {
    "P1": 0,
    "P2": 1,
    "P3": 2
}

# Report - 진단 우선순위
def sort_issues(issues: list):

    return sorted(
        issues,
        key=lambda issue: PRIORITY_ORDER.get(
            issue.get("priority"),
            3
        )
    )

# Merge
def merge_limitations(*groups):

    limitations = []

    for group in groups:

        for item in group or []:

            if item and item not in limitations:
                limitations.append(item)

    return limitations


# Report 진단
def prepare_diagnostic_data(
    audit: dict,
    free_report: dict
):

    return {
        "scores": audit.get("scores") or {},

        "health_score": free_report.get(
            "health_score"
        ),

        "observed_health_score": free_report.get(
            "observed_health_score"
        ),

        "coverage": free_report.get(
            "coverage"
        ),

        "measured_categories": free_report.get(
            "measured_categories", []
        ),

        "partial_categories": free_report.get(
            "partial_categories", []
        ),

        "unmeasured_categories": free_report.get(
            "unmeasured_categories", []
        ),

        "categories": free_report.get(
            "categories", {}
        ),

        "metrics": free_report.get(
            "metrics", {}
        ),

        "pagespeed_scores": audit.get(
            "pagespeed_scores", {}
        ),
    }

# Report 생성 - Premium
async def generate_premium_report(
    audit: dict,
    report_id: str,
    free_report: dict
):
    
    browser = audit.get("browser") or {}
    audit_type = audit.get("audit_type", "website")
    analysis, vision = await asyncio.gather(
        analyze_audit(audit),
        analyze_vision(browser, audit_type),
        return_exceptions=True
    )

    errors = []

    if isinstance(analysis, Exception):
        errors.append("analysis")
        analysis = None

    if isinstance(vision, Exception):
        errors.append("vision")
        vision = None

    if vision is None and "vision" not in errors:
        errors.append("vision")

    if analysis is None:
        raise RuntimeError(
            "기본 AI 분석에 실패했습니다."
        )

    issues = analysis.get("issues", [])

    issues = sorted(
        issues,
        key=lambda issue: PRIORITY_ORDER.get(
            issue.get("priority"), 3
        )
    )

    diagnostic = prepare_diagnostic_data(
        audit,
        free_report
    )

    # ==========================================
    # Vision Box 
    # ==========================================

    if vision:

        vision["annotation"] = None

        screenshot = (
            audit.get("browser") or {}
        ).get("screenshot")

        if isinstance(screenshot, dict):
            screenshot_filename = screenshot.get("filename")
        else:
            screenshot_filename = screenshot

        if screenshot_filename:
            
            try:
                annotation = await asyncio.to_thread(
                    generate_vision_box,
                    filename=screenshot_filename,
                    issues=vision["issues"],
                )

                print("[ANNOTATION]", annotation, flush=True)

                vision["annotation"] = annotation

                print("[PREMIUM] Vision Box completed", flush=True)

            except Exception as exc:

                print(
                    "[PREMIUM] Vision Box failed:",
                    type(exc).__name__
                )

    # ==========================================
    # Premium Report 
    # ==========================================

    premium_report = {
        "schema_version": "1.0",
        "audit_type": audit_type,
        "summary": analysis["summary"],

        **diagnostic,

        "strengths": analysis["strengths"],
        "issues": issues,
        "quick_wins": analysis["quick_wins"],
        "improvement_roadmap": (
            analysis["improvement_roadmap"]
        ),
        "vision": vision,

        "limitations": merge_limitations(
            analysis.get("limitations", []),
            vision.get("limitations", [])
            if vision else []
        ),

        "master_prompt": None
    }
    

    # Master Prompt 생성
    if not errors and audit.get("status") == "completed":

        try:

            print("[PREMIUM] Master Prompt started")

            master_prompt = await generate_master_prompt(
                premium_report
            )

            if len(master_prompt["prompt"]) > 1000:

                raise ValueError(
                    "Master Prompt 길이 초과"
                )

            premium_report["master_prompt"] = (
                master_prompt
            )

            print("[PREMIUM] Master Prompt completed")

        except Exception as exc:

            errors.append("master_prompt")

            print(
                "[PREMIUM] Master Prompt failed:",
                type(exc).__name__
            )

    return {
        "report_id": report_id,

        "audit_id": audit["audit_id"],

        "url": audit["url"],

        "device": audit["device"],

        "audit_type": audit.get(
            "audit_type", "website"
        ),

        "status": (
            "partial"
            if errors
            or audit.get("status") != "completed"
            else "completed"
        ),

        "generated_at": datetime.now(
            timezone.utc
        ).isoformat(),

        "premium": premium_report,

        "errors": errors
    }


# Premium 생성 프로세스
async def process_premium_report(report_id: str):

    # 1. 기존 리포트 조회
    report = await get_report(report_id)

    if report is None:

        raise ValueError(
            "리포트를 찾을 수 없습니다."
        )

    # 2. 기존 생성 상태 확인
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
    claimed = await claim_premium_report(
        report_id
    )

    if claimed is None:

        print("[PREMIUM] Already claimed")

        return await get_report(report_id)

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

        # 6. Premium AI 분석 실행

        result = await generate_premium_report(
            audit,
            report_id,
            free_report
        )

        # 7. Supabase 저장

        saved = await save_premium_report(
            result
        )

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