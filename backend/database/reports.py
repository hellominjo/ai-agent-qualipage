"""Report database operations."""

import os
from pathlib import Path
from datetime import datetime, timezone

from dotenv import load_dotenv
from supabase import create_client
from database.supabase import get_database

BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")

supabase = create_client(
    os.environ["SUPABASE_URL"],
    os.environ["SUPABASE_SERVICE_ROLE_KEY"]
)

# Report 저장
async def save_report(report: dict):

    db = await get_database()

    payload = {
        "id": report["report_id"],
        "audit_id": report["audit_id"],
        "status": report["status"],
        "free_report": report["free"],
        "premium_report": None,
        "premium_status": "pending",
        "errors": report.get("errors", []),
        "created_at": report["created_at"]
    }

    response = await (
        db.table("reports")
        .insert(payload)
        .execute()
    )

    return response.data[0] if response.data else None


# Report 조회
def get_report(report_id: str) -> dict:

    response = (
        supabase.schema("qualipage")
        .table("reports")
        .select("*")
        .eq("id", report_id)
        .execute()
    )

    if not response.data:
        raise ValueError(f"Report not found: {report_id}")

    return response.data[0]

# PDF 업로드 정보 업데이트
def update_report_storage(
    report_id: str,
    storage_result: dict
) -> dict:

    now = datetime.now(timezone.utc).isoformat()

    payload = {
        "storage_path": storage_result["storage_path"],
        "file_name": storage_result["file_name"],
        "file_size": storage_result["file_size"],
        "uploaded_at": now,
        "updated_at": now
    }

    response = (
        supabase.schema("qualipage")
        .table("reports")
        .update(payload)
        .eq("id", report_id)
        .execute()
    )

    if not response.data:
        raise RuntimeError("Failed to update report storage")

    return response.data[0]

# 이메일 발송 상태 업데이트
def update_delivery_status(
    report_id: str,
    status: str,
    error: str | None = None,
    message_id: str | None = None
) -> dict:

    if status not in (
        "pending",
        "sending",
        "sent",
        "failed"
    ):
        raise ValueError("Invalid delivery status")

    now = datetime.now(timezone.utc).isoformat()

    payload = {
        "delivery_status": status,
        "delivery_error": error if status == "failed" else None,
        "updated_at": now
    }

    if status == "sent":
        payload["delivered_at"] = now
        payload["delivery_message_id"] = message_id

    response = (
        supabase.schema("qualipage")
        .table("reports")
        .update(payload)
        .eq("id", report_id)
        .execute()
    )

    if not response.data:
        raise RuntimeError("Failed to update delivery status")

    return response.data[0]


# Report 진단 결과 조회 - Free
async def get_report_by_audit(audit_id: str):

    db = await get_database()

    response = await (
        db.table("reports")
        .select("id,status,free_report")
        .eq("audit_id", audit_id)
        .order("created_at", desc=True)
        .limit(1)
        .execute()
    )

    return response.data[0] if response.data else None


# Report 생성 - Premium
async def claim_premium_report(report_id: str):

    db = await get_database()

    response = await (
        db.table("reports")
        .update({
            "premium_status": "generating",
            "premium_errors": []
        })
        .eq("id", report_id)
        .eq("premium_status", "queued")
        .execute()
    )

    return response.data[0] if response.data else None


# Report 저장 - Premium
async def save_premium_report(report: dict):

    db = await get_database()

    errors = report.get("errors", [])

    is_completed = (
        report["status"] == "completed"
        and not errors
        and report["premium"].get("vision") is not None
    )

    if not is_completed and not errors:
        errors = ["partial_analysis"]

    payload = {
        "premium_report": report["premium"],

        "premium_status": (
            "completed"
            if is_completed
            else "failed"
        ),

        "premium_generated_at": (
            report["generated_at"]
            if is_completed
            else None
        ),

        "premium_errors": errors
    }

    response = await (
        db.table("reports")
        .update(payload)
        .eq("id", report["report_id"])
        .eq("premium_status", "generating")
        .execute()
    )

    if not response.data:

        raise RuntimeError(
            "Premium 리포트 저장에 실패했습니다."
        )

    return response.data[0]


# Premium 생성 실패
async def fail_premium_report(
    report_id: str,
    errors: list[str]
):

    db = await get_database()

    response = await (
        db.table("reports")
        .update({
            "premium_status": "failed",
            "premium_errors": errors,
            "premium_generated_at": None
        })
        .eq("id", report_id)
        .eq("premium_status", "generating")
        .execute()
    )

    return response.data[0] if response.data else None

# Premium 생성 대기 상태 설정
async def queue_premium_report(report_id: str):

    db = await get_database()

    response = await (
        db.table("reports")
        .update({
            "premium_status": "queued",
            "premium_errors": [],
            "updated_at": datetime.now(
                timezone.utc
            ).isoformat()
        })
        .eq("id", report_id)
        .in_("premium_status", ["pending", "failed"])
        .execute()
    )

    return response.data[0] if response.data else None