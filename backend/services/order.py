"""QualiPage order processing service."""

import os
import asyncio

from pathlib import Path
from dotenv import load_dotenv

from schemas.order import ProductCode

from database.orders import (
    create_order,
    get_order,
    supabase,
    update_order_processing,
)

from database.audits import get_audit

from database.reports import (
    get_report,
    queue_premium_report,
    update_report_storage,
    update_delivery_status
)

from services.premium import process_premium_report
from services.pdf import generate_pdf
from services.storage import (
    upload_report,
    create_download_url
)
from services.email import send_report_email

from services.premium import (
    process_premium_report,
    get_screenshot_filename,
)

from services.storage import (
    STORAGE_MODE,
    upload_report,
    create_download_url,
    download_image,
    cleanup_local_files,
)


BASE_DIR = Path(__file__).resolve().parents[1]

PAYMENT_MODE = "payapp"
REPORT_PRICE = int(os.environ["REPORT_PRICE"])
REPORT_CURRENCY = "KRW"

load_dotenv(BASE_DIR / ".env")

PAYMENT_MODE = os.getenv("PAYMENT_MODE", "")
REPORT_PRICE = int(os.environ["REPORT_PRICE"])
REPORT_CURRENCY = os.getenv("REPORT_CURRENCY", "KRW")


# ==========================================
# Order Creation
# ==========================================


def create_report_order(
    report_id: str | None,
    email: str,
    product_code: ProductCode = "report",
    amount: int | None = None,
    buyer_name: str | None = None
) -> dict:

    email = email.strip()

    if not email or "@" not in email:
        raise ValueError("Invalid email address")

    # 리포트 상품 검증
    if product_code == "report":

        if not report_id:
            raise ValueError("Report ID is required")

        report = get_report(report_id)

        if not report:
            raise ValueError("Report not found")

        response = (
            supabase.schema("qualipage")
            .table("audits")
            .select("status")
            .eq("id", report["audit_id"])
            .execute()
        )

        if not response.data:
            raise RuntimeError("Audit not found")

        audit_status = response.data[0]["status"]

        if audit_status != "completed":
            raise ValueError("Audit is not completed")

    # 일반 상품 검증
    else:

        if report_id is not None:
            raise ValueError("Invalid report ID")

    # 주문 금액 검증
    if amount is None or amount < 0:
        raise ValueError("Invalid payment amount")

    is_free = amount == 0

    # 주문 생성
    return create_order(
        product_code=product_code,
        report_id=report_id,
        buyer_name=buyer_name.strip() or None if buyer_name else None,
        email=email,
        amount=amount,
        currency=REPORT_CURRENCY,
        payment_provider="free" if is_free else "payapp",
        status="paid" if is_free else "pending"
    )


async def update_order_step(
    order_id: str,
    step: int,
    status: str = "processing",
    error: str | None = None,
) -> dict:

    result = await asyncio.to_thread(
        update_order_processing,
        order_id=order_id,
        status=status,
        current_step=step,
        error=error,
    )

    print(
        f"[ORDER] {order_id} | "
        f"status={status} | step={step}",
        flush=True,
    )

    return result

# ==========================================
# Restore Report Images
# ==========================================

async def restore_report_images(
    audit_record: dict,
    audit: dict,
    report: dict
) -> None:

    if STORAGE_MODE != "supabase":
        return

    browser = audit.get("browser") or {}

    screenshot_filename = get_screenshot_filename(
        browser
    )

    screenshot_storage_path = audit_record.get(
        "screenshot_path"
    )

    if screenshot_filename:

        await download_image(
            storage_path=screenshot_storage_path,
            filename=screenshot_filename,
            image_type="screenshot"
        )

    premium = report.get("premium_report") or {}
    vision = premium.get("vision") or {}
    annotation = vision.get("annotation") or {}

    annotated_filename = annotation.get(
        "annotated_filename"
    )

    annotation_storage_path = annotation.get(
        "storage_path"
    )

    if annotated_filename:

        await download_image(
            storage_path=annotation_storage_path,
            filename=annotated_filename,
            image_type="annotation"
        )


# ==========================================
# Order Processing
# ==========================================

async def _process_report_order(order_id: str) -> dict:

    # --------------------------------------
    # STEP 01. Order Validation
    # --------------------------------------

    print("[ORDER] Validate order")

    order = await asyncio.to_thread(
        get_order,
        order_id
    )

    if order["status"] != "paid":
        raise ValueError("Order is not approved")

    if PAYMENT_MODE != "free":
        raise NotImplementedError(
            "PayApp verification is not implemented"
        )

    if (
        order["payment_provider"] != "free"
        or order["amount"] != 0
    ):
        raise ValueError("Invalid free order")

    report_id = order["report_id"]
    email = order["email"]

    await update_order_step(order_id, 1)

    report = await asyncio.to_thread(
        get_report,
        report_id
    )

    audit_record = await get_audit(
        report["audit_id"]
    )

    if not audit_record:
        raise ValueError("Audit not found")

    audit = audit_record.get("raw_data")

    if not isinstance(audit, dict):
        raise ValueError("Audit raw data not found")

    if audit.get("status") != "completed":
        raise ValueError("Audit is not completed")

    audit_type = audit.get("audit_type", "website")
    website_url = audit["url"]

    print("[ORDER] Order validated")

    # --------------------------------------
    # STEP 02. Premium Report
    # --------------------------------------

    print("[ORDER] Generate premium report")

    await update_order_step(order_id, 2)

    # Premium 진행 상태 Callback
    async def on_premium_progress(step: int) -> None:

        await update_order_step(
            order_id=order_id,
            step=step,
        )

    if report["premium_status"] != "completed":

        if report["premium_status"] in (
            "pending",
            "failed"
        ):

            await queue_premium_report(report_id)

        report = await process_premium_report(
            report_id,
            on_progress=on_premium_progress,
        )

    else:

        print("[ORDER] Reuse existing premium report")


    if report["premium_status"] != "completed":

        raise RuntimeError(
            "Premium report generation is not completed"
        )

    if not report.get("premium_report"):
        raise RuntimeError("Premium report is empty")

    print("[ORDER] Premium report completed")


    # --------------------------------------
    # STEP 03. PDF Generation
    # --------------------------------------

    await update_order_step(order_id, 4)
    
    if not report.get("storage_path"):

        print("[ORDER] Generate PDF")

        await restore_report_images(
            audit_record=audit_record,
            audit=audit,
            report=report
        )

        pdf_data = {
            "report_id": report_id,
            "audit_id": report["audit_id"],
            "url": website_url,
            "device": audit["device"],
            "audit_type": audit_type,
            "status": "completed",
            "generated_at": report[
                "premium_generated_at"
            ],
            "premium": report["premium_report"],
            "errors": report.get(
                "premium_errors", []
            )
        }

        pdf_result = await generate_pdf(pdf_data)

        if pdf_result["status"] != "completed":
            raise RuntimeError("PDF generation failed")

        pdf_path = Path(pdf_result["path"])

        if not pdf_path.exists():
            raise FileNotFoundError(
                "Generated PDF not found"
            )

        print("[ORDER] PDF generated")


        # ----------------------------------
        # STEP 04. Storage Upload
        # ----------------------------------

        print("[ORDER] Upload PDF")

        storage_result = await asyncio.to_thread(
            upload_report,
            report_id=report_id,
            audit_type=audit_type,
            pdf_path=pdf_path
        )

        print("[ORDER] PDF uploaded")


        # ----------------------------------
        # STEP 05. Update Report
        # ----------------------------------

        report = await asyncio.to_thread(
            update_report_storage,
            report_id,
            storage_result
        )

        print("[ORDER] Storage information saved")

        cleanup_local_files(
            report_filename=pdf_path.name
        )

    else:

        print("[ORDER] Reuse existing PDF")


    # --------------------------------------
    # STEP 06. Signed URL
    # --------------------------------------

    print("[ORDER] Create signed URL")

    download_url = await asyncio.to_thread(
        create_download_url,
        report["storage_path"]
    )

    print("[ORDER] Signed URL created")


    # --------------------------------------
    # STEP 07. Email Delivery
    # --------------------------------------

    print("[ORDER] Send email")

    await asyncio.to_thread(
        update_delivery_status,
        report_id=report_id,
        status="sending"
    )

    try:

        email_result = await asyncio.to_thread(
            send_report_email,
            email=email,
            website_url=website_url,
            audit_type=audit_type,
            download_url=download_url
        )

        if email_result["status"] != "sent":

            raise RuntimeError(
                "Email delivery failed"
            )

    except Exception as exc:

        await asyncio.to_thread(
            update_delivery_status,
            report_id=report_id,
            status="failed",
            error=type(exc).__name__
        )

        raise

    print("[ORDER] Email sent")


    # --------------------------------------
    # STEP 08. Save Delivery Result
    # --------------------------------------

    # 이메일 발송 완료 상태 저장
    report = await asyncio.to_thread(
        update_delivery_status,
        report_id=report_id,
        status="sent",
        message_id=email_result["message_id"],
    )

    print("[ORDER] Delivery result saved")

    # 주문 처리 완료 상태 저장
    await update_order_step(
        order_id=order_id,
        step=5,
        status="completed",
    )

    # --------------------------------------
    # STEP 09. Return Result
    # --------------------------------------

    return {
        "order_id": order_id,
        "report_id": report_id,
        "status": "completed",
        "payment_provider": order[
            "payment_provider"
        ],
        "amount": order["amount"],
        "email": email,
        "audit_type": audit_type,
        "premium_status": report[
            "premium_status"
        ],
        "storage_path": report[
            "storage_path"
        ],
        "file_name": report["file_name"],
        "file_size": report["file_size"],
        "delivery_status": report[
            "delivery_status"
        ],
        "delivered_at": report["delivered_at"],
        "message_id": report[
            "delivery_message_id"
        ]
    }

# ==========================================
# Order Temporary File Cleanup
# ==========================================

async def cleanup_order_files(
    report_id: str
) -> None:

    if STORAGE_MODE != "supabase":
        return

    report = await asyncio.to_thread(
        get_report,
        report_id
    )

    if not report:
        return

    audit_record = await get_audit(
        report["audit_id"]
    )

    audit = (
        (audit_record or {}).get("raw_data") or {}
    )

    browser = audit.get("browser") or {}

    screenshot_filename = get_screenshot_filename(
        browser
    )

    premium = report.get("premium_report") or {}
    vision = premium.get("vision") or {}
    annotation = vision.get("annotation") or {}

    cleanup_local_files(
        screenshot_filename=screenshot_filename,
        annotated_filename=annotation.get(
            "annotated_filename"
        ),
        report_filename=report.get("file_name")
    )


# 전체 예외 처리 함수 
async def process_report_order(order_id: str) -> dict:

    order = await asyncio.to_thread(
        get_order,
        order_id,
    )

    if not order:
        raise ValueError("Order not found")

    if order["status"] != "paid":
        raise ValueError("Order is not paid")

    if order["processing_status"] == "completed":
        raise ValueError("Order already completed")

    if order["processing_status"] == "processing":
        raise ValueError("Order already processing")

    try:

        return await _process_report_order(order_id)

    except Exception as exc:

        try:

            latest_order = await asyncio.to_thread(
                get_order,
                order_id,
            )

            if latest_order:
                await update_order_step(
                    order_id=order_id,
                    step=latest_order.get("current_step", 0),
                    status="failed",
                    error=type(exc).__name__,
                )

        except Exception as update_exc:

            print(
                f"[ORDER] Failed to update status: "
                f"{type(update_exc).__name__}",
                flush=True,
            )

        print(
            f"[ORDER] Processing failed: "
            f"{type(exc).__name__}",
            flush=True,
        )

        raise
    
    finally:

        if STORAGE_MODE == "supabase":

            try:

                await cleanup_order_files(
                    report_id=order["report_id"]
                )

            except Exception as cleanup_exc:

                print(
                    f"[ORDER] Cleanup failed: {cleanup_exc}",
                    flush=True
                )