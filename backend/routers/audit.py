from uuid import UUID

from fastapi import APIRouter, HTTPException

from schemas.audit import AuditRequest

from services.audit import run_audit
from services.report import generate_report
from services.storage import upload_screenshot

from urllib.parse import urlsplit, urlunsplit

from database.audits import (
    save_audit,
    get_audit
)

from database.reports import (
    save_report,
    get_report_by_audit
)

router = APIRouter(
    prefix="/api/audits",
    tags=["Audits"]
)


@router.post("")
async def create_audit(request: AuditRequest):

    url = str(request.url)

    # 루트 경로의 슬래시만 제거
    parts = urlsplit(url)

    if parts.path == "/":
        url = urlunsplit(parts._replace(path=""))

    audit = await run_audit(
        url=url,
        mobile=request.mobile,
        audit_type=request.audit_type
    )
    
    if audit["status"] == "failed":

        if "domain_not_found" in audit.get("errors", []):
            raise HTTPException(
                status_code=422,
                detail="웹사이트에 접속할 수 없습니다. 입력한 주소를 다시 확인해 주세요."
            )

        raise HTTPException(
            status_code=502,
            detail="웹사이트 진단에 실패했습니다. 잠시 후 다시 시도해 주세요."
        )
    
    screenshot_path = await upload_screenshot(
        audit_id=audit["audit_id"],
        browser=audit["browser"],
        audit_type=audit["audit_type"],
        url=audit["url"]
    )
    
    # 스크린샷 저장 로직 유지
    await save_audit(
        audit,
        screenshot_path=screenshot_path
    )

    # 무료 리포트 생성 (AI 호출 없음)
    report = generate_report(audit)

    await save_report(report)

    return {
        "audit_id": audit["audit_id"],
        "report_id": report["report_id"],
        "url": audit["url"],
        "device": audit["device"],
        "audit_type": audit["audit_type"],
        "status": audit["status"],
        "report_status": report["status"],
        "scores": audit["scores"],
        "report": report["free"]
    }


@router.get("/{audit_id}")
async def read_audit(audit_id: UUID):

    audit = await get_audit(str(audit_id))

    if not audit:
        raise HTTPException(
            status_code=404,
            detail="진단 결과를 찾을 수 없습니다."
        )

    report = await get_report_by_audit(str(audit_id))

    return {
        "audit_id": audit["id"],
        "report_id": report["id"] if report else None,
        "url": audit["url"],
        "audit_type": audit.get("audit_type", "website"),
        "device": audit["device"],
        "status": audit["status"],
        "report_status": report["status"] if report else None,
        "scores": audit["scores"],
        "report": report["free_report"] if report else None,
        "created_at": audit["created_at"]
    }