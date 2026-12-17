from fastapi import FastAPI, HTTPException

from pydantic import BaseModel, HttpUrl

from services.pagespeed import analyze_pagespeed
from services.browser import analyze_browser
from services.audit import run_audit
from services.analyzer import analyze_audit
from services.report import generate_report
from services.vision import analyze_vision

from database.audits import save_audit, get_audit
from database.reports import save_report, get_report

from services.storage import upload_screenshot

from routers.audit import router as audit_router
from routers.report import router as report_router
from routers.order import router as order_router
from routers.contact import router as contact_router

from uuid import UUID

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="QualiPage API",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3000",
        "https://ai-qualipage.vercel.app",
        "https://qualipage.zerofound.io"
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

app.include_router(audit_router)
app.include_router(report_router)
app.include_router(order_router)
app.include_router(contact_router)

class AuditRequest(BaseModel):
    url: HttpUrl

class BrowserAuditRequest(BaseModel):
    url: HttpUrl
    mobile: bool = True



@app.get("/health", tags=["System"])
async def health():
    return {"status": "ok"}


# PageSpeed 단독 진단
@app.post("/api/audit", tags=["Audits"])
async def audit(request: AuditRequest):

    result = await analyze_pagespeed(
        str(request.url)
    )

    return result

# Playwright 단독 진단
@app.post("/api/audit/browser", tags=["Audits"])
async def browser_audit(
    request: BrowserAuditRequest
):
    return await analyze_browser(
        str(request.url),
        request.mobile
    )

# 전체 통합 진단
@app.post("/api/audit/full", tags=["Audits"])
async def full_audit(
    request: BrowserAuditRequest
):
    return await run_audit(
        str(request.url),
        mobile=request.mobile
    )

# Analyzer :  AI 분석 테스트
@app.post("/api/audit/analysis", tags=["Audits"])
async def audit_analysis(
    request: BrowserAuditRequest
):

    audit = await run_audit(
        str(request.url),
        mobile=request.mobile
    )

    analysis = await analyze_audit(audit)

    return {
        "audit_id": audit["audit_id"],
        "url": audit["url"],
        "scores": audit["scores"],
        "analysis": analysis
    }

# 진단 리포트 미리보기
@app.post("/api/report/preview", tags=["Reports"])
async def report_preview(request: BrowserAuditRequest):

    # 1. 웹사이트 진단
    audit = await run_audit(
        str(request.url),
        mobile=request.mobile
    )

    if audit["status"] == "failed":
        raise HTTPException(
            status_code=502,
            detail="웹사이트 진단에 실패했습니다."
        )

    # 2. 스크린샷 업로드
    screenshot_path = await upload_screenshot(
        audit_id=audit["audit_id"],
        browser=audit["browser"],
        audit_type=audit["audit_type"],
        url=audit["url"]
    )

    # 3. 진단 결과 저장
    await save_audit(
        audit,
        screenshot_path=screenshot_path
    )

    # 4. AI 리포트 생성
    report = await generate_report(audit)

    # 5. 리포트 저장
    await save_report(report)

    # 6. 테스트 결과 반환
    return {
        **report,
        "screenshot_path": screenshot_path,
        "saved": True
    }

# Analyzer
@app.post("/api/audit/vision", tags=["Audits"])
async def audit_vision(request: BrowserAuditRequest):

    browser = await analyze_browser(
        str(request.url),
        mobile=request.mobile
    )

    vision = await analyze_vision(browser)

    return {
        "url": str(request.url),
        "device": browser.get("device"),
        "screenshot": browser.get("screenshot"),
        "vision": vision
    }

from uuid import UUID

# 리포트 조회기능
@app.get("/api/reports/{report_id}/free", tags=["Reports"])
async def read_free_report(report_id: UUID):

    report = await get_report(str(report_id))

    if not report:
        raise HTTPException(
            status_code=404,
            detail="리포트를 찾을 수 없습니다."
        )

    return {
        "report_id": report["id"],
        "audit_id": report["audit_id"],
        "status": report["status"],
        "report": report["free_report"],
        "created_at": report["created_at"]
    }