import os
from pathlib import Path
from dotenv import load_dotenv
import hashlib
import hmac
import asyncio

from fastapi import FastAPI, HTTPException

from pydantic import BaseModel, HttpUrl

from services.pagespeed import analyze_pagespeed
from services.browser import analyze_browser
from services.audit import run_audit
from services.analyzer import analyze_audit
from services.report import generate_report
from services.vision import analyze_vision
from services.email import send_payment_email
from services.order import process_report_order


from database.orders import update_order_processing
from database.orders import get_order, update_order_payment
from database.audits import save_audit, get_audit
from database.reports import save_report, get_report

from services.storage import upload_screenshot

from routers.audit import router as audit_router
from routers.report import router as report_router
from routers.order import router as order_router
from routers.contact import router as contact_router

from fastapi import Request
from fastapi.responses import PlainTextResponse
from fastapi import Request, BackgroundTasks
from fastapi.responses import PlainTextResponse

from uuid import UUID

from fastapi.middleware.cors import CORSMiddleware

# 환경변수 로드
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

# PayApp 연동 정보
PAYAPP_USERID = os.environ["PAYAPP_USERID"]
PAYAPP_LINKKEY = os.environ["PAYAPP_LINKKEY"]
PAYAPP_LINKVAL = os.environ["PAYAPP_LINKVAL"]
PAYAPP_REQUESTKEY = os.environ["PAYAPP_REQUESTKEY"]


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

# 결제
@app.post("/api/payments/feedback", tags=["Payments"])
async def payment_feedback(
    request: Request,
    background_tasks: BackgroundTasks
):
    form = await request.form()
    data = dict(form)

    userid = str(data.get("userid", ""))
    linkkey = str(data.get("linkkey", ""))
    linkval = str(data.get("linkval", ""))

    order_id = data.get("var1")
    payment_id = data.get("mul_no")
    pay_state = data.get("pay_state")

    # 01. PayApp 연동 정보 검증
    if not (
        hmac.compare_digest(userid, PAYAPP_USERID)
        and hmac.compare_digest(linkkey, PAYAPP_LINKKEY)
        and hmac.compare_digest(linkval, PAYAPP_LINKVAL)
    ):
        return PlainTextResponse("FAIL", status_code=403)

    # 02. 필수 정보 검증
    if not order_id or not payment_id:
        return PlainTextResponse("FAIL", status_code=400)

    try:
        amount = int(data.get("price", 0))
    except (ValueError, TypeError):
        return PlainTextResponse("FAIL", status_code=400)

    # 03. 주문 조회
    order = await asyncio.to_thread(get_order, order_id)

    if not order:
        return PlainTextResponse("FAIL", status_code=404)

    # 04. 주문 금액 및 결제수단 검증
    if (
        amount <= 0
        or order["amount"] != amount
        or order["payment_provider"] != "payapp"
    ):
        return PlainTextResponse("FAIL", status_code=400)

    # 05. 최초 결제 요청
    if pay_state == "1" and order["status"] == "pending":
        print("[PAYAPP] Payment request verified", flush=True)
        return PlainTextResponse("SUCCESS")

    # 06. 결제 완료 처리
    if pay_state == "4":

        responsedate = str(data.get("responsedate", ""))
        received_hash = str(data.get("hash", "")).lower()

        # 해시 필수 정보 확인
        if not responsedate or not received_hash:
            return PlainTextResponse("FAIL", status_code=403)

        # PayApp 해시 검증
        expected_hash = hashlib.sha256(
            (
                userid
                + responsedate
                + PAYAPP_REQUESTKEY
            ).encode("utf-8")
        ).hexdigest()

        if not hmac.compare_digest(
            received_hash,
            expected_hash
        ):
            return PlainTextResponse("FAIL", status_code=403)

        # 동일 결제 중복 통보 확인
        if order["status"] == "paid":
            if order["payment_id"] == payment_id:
                return PlainTextResponse("SUCCESS")

            return PlainTextResponse("FAIL", status_code=409)

        # DB 결제 완료 업데이트
        result = await asyncio.to_thread(
            update_order_payment,
            order_id=order_id,
            payment_id=payment_id,
            amount=amount
        )

        if result is None:
            latest_order = await asyncio.to_thread(
                get_order, order_id
            )

            if (
                latest_order
                and latest_order["status"] == "paid"
                and latest_order["payment_id"] == payment_id
                and latest_order["amount"] == amount
            ):
                return PlainTextResponse("SUCCESS")

            return PlainTextResponse("FAIL", status_code=409)

        try:
            await asyncio.to_thread(
                send_payment_email,
                email=result["email"],
                product_code=result["product_code"],
                order_id=order_id,
                amount=result["amount"],
                paid_at=result["paid_at"],
                buyer_name=result.get("buyer_name") or "",
            )

        except Exception as exc:
            await asyncio.to_thread(
                update_order_processing,
                order_id=order_id,
                status="failed",
                current_step=result["current_step"],
                error=f"mail_failed: {exc}",
            )

        print("[PAYAPP] Payment completed", flush=True)
        print("Order ID:", order_id, flush=True)
        print("Payment ID:", payment_id, flush=True)

        # 리포트 상품 후속 처리
        if result["product_code"] == "report":
            background_tasks.add_task(
                process_report_order,
                order_id,
            )

        return PlainTextResponse("SUCCESS")

    # 07. 기타 결제 상태 (추후 구현)
    return PlainTextResponse(
        "NOT_IMPLEMENTED",
        status_code=503
    )