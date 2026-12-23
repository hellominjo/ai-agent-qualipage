import os

import hashlib
import hmac
import secrets

from datetime import datetime, timezone

from pathlib import Path
from dotenv import load_dotenv
from supabase import create_client

from schemas.order import ProductCode

BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")

supabase = create_client(
    os.environ["SUPABASE_URL"],
    os.environ["SUPABASE_SERVICE_ROLE_KEY"]
)


# 주문 생성
def create_order(
    report_id: str | None,
    email: str,
    amount: int,
    currency: str,
    payment_provider: str,
    status: str = "pending",
    product_code: ProductCode = "report",
    buyer_name: str | None = None
) -> dict:

    payload = {
       "product_code": product_code,
       "report_id": report_id,
       "buyer_name": buyer_name,
       "email": email,
       "amount": amount,
       "currency": currency,
       "status": status,
       "payment_provider": payment_provider
    }

    response = (
        supabase.schema("qualipage")
        .table("orders")
        .insert(payload)
        .execute()
    )

    if not response.data:
        raise RuntimeError("Failed to create order")

    return response.data[0]



# 주문 상태 조회
def get_order(order_id: str) -> dict | None:

    response = (
        supabase
        .schema("qualipage")
        .table("orders")
        .select("*")
        .eq("id", order_id)
        .limit(1)
        .execute()
    )

    if not response.data:
        return None

    return response.data[0]

# 주문 결제 완료 업데이트
def update_order_payment(
    order_id: str,
    payment_id: str,
    amount: int,
) -> dict | None:

    if not payment_id or amount <= 0:
        raise ValueError("Invalid payment information")

    payload = {
        "status": "paid",
        "payment_id": payment_id,
        "paid_at": datetime.now(timezone.utc).isoformat(),
    }

    response = (
        supabase.schema("qualipage")
        .table("orders")
        .update(payload)
        .eq("id", order_id)
        .eq("status", "pending")
        .eq("payment_provider", "payapp")
        .eq("amount", amount)
        .execute()
    )

    if not response.data:
        return None

    return response.data[0]

# 주문 처리 상태 업데이트
def update_order_processing(
    order_id: str,
    status: str,
    current_step: int,
    error: str | None = None,
) -> dict:

    valid_statuses = {
        "pending",
        "processing",
        "completed",
        "failed",
        "mail_failed"
    }

    if status not in valid_statuses:
        raise ValueError("Invalid processing status")

    if not 0 <= current_step <= 5:
        raise ValueError("Invalid current step")

    if status == "completed" and current_step != 5:
        raise ValueError("Completed order must have step 5")

    payload = {
        "processing_status": status,
        "current_step": current_step,
        "processing_error": error if status in ("failed", "mail_failed") else None,
        "completed_at": (
            datetime.now(timezone.utc).isoformat()
            if status == "completed"
            else None
        ),
    }

    response = (
        supabase.schema("qualipage")
        .table("orders")
        .update(payload)
        .eq("id", order_id)
        .execute()
    )

    if not response.data:
        raise ValueError("Order not found")

    return response.data[0]

# 주문 조회 토큰 발급 함수
def create_order_access_token(order_id: str) -> str:

    access_token = secrets.token_urlsafe(32)

    token_hash = hashlib.sha256(
        access_token.encode("utf-8")
    ).hexdigest()

    response = (
        supabase.schema("qualipage")
        .table("orders")
        .update({
            "access_token_hash": token_hash
        })
        .eq("id", order_id)
        .is_("access_token_hash", "null")
        .execute()
    )

    if not response.data:
        raise ValueError(
            "Order not found or access token already issued"
        )

    return access_token

# 주문 조회 권한 검증 함수
def verify_order_access_token(
    order: dict,
    access_token: str,
) -> bool:

    stored_hash = order.get("access_token_hash")

    if not stored_hash or not access_token:
        return False

    token_hash = hashlib.sha256(
        access_token.encode("utf-8")
    ).hexdigest()

    return hmac.compare_digest(
        stored_hash,
        token_hash,
    )