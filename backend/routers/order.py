import asyncio
import logging

from uuid import UUID

from fastapi import (
    APIRouter,
    BackgroundTasks,
    HTTPException,
    Depends,
    Response,
)

from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials,
)

from schemas.order import (
    OrderRequest,
    OrderResponse,
    OrderStatusResponse,
)

from database.orders import (
    get_order,
    create_order_access_token,
    verify_order_access_token,
)

from database.reports import get_report

from services.order import (
    create_report_order,
    process_report_order,
)

from services.storage import create_download_url


router = APIRouter(
    prefix="/api/orders",
    tags=["Orders"]
)

logger = logging.getLogger(__name__)

security = HTTPBearer(auto_error=False)


# ---------------------------------
# Order Progress Messages
# ---------------------------------

STEP_MESSAGES = {
    0: "주문이 접수되었습니다.",
    1: "진단 데이터를 확인하고 있습니다.",
    2: "AI 상세 분석을 진행하고 있습니다.",
    3: "AI 개선 가이드를 생성하고 있습니다.",
    4: "PDF 리포트 생성 및 발송을 진행하고 있습니다.",
    5: "리포트 생성 및 이메일 발송이 완료되었습니다.",
}


# ---------------------------------
# Background Processing
# ---------------------------------

async def run_order_processing(order_id: str):

    try:

        await process_report_order(order_id)

        logger.info(
            "[ORDER] Processing completed: %s",
            order_id
        )

    except Exception:

        logger.exception(
            "[ORDER] Processing failed: %s",
            order_id
        )


# ---------------------------------
# Create Order
# POST /api/orders
# ---------------------------------

@router.post(
    "",
    response_model=OrderResponse,
    status_code=202
)
async def create_order(
    request: OrderRequest,
    background_tasks: BackgroundTasks,
    response: Response,
):

    response.headers["Cache-Control"] = "no-store"

    try:

        # 1. 주문 생성
        order = await asyncio.to_thread(
            create_report_order,
            product_code=request.product_code,
            report_id=(
                str(request.report_id)
                if request.report_id is not None
                else None
            ),
            buyer_name=request.buyer_name,
            email=str(request.email),
            amount=request.amount,
        )

        order_id = str(order["id"])

        # 2. 주문 조회용 Access Token 발급
        access_token = await asyncio.to_thread(
            create_order_access_token,
            order_id,
        )

        # 3. 주문 승인 시 Background 처리
        if (
            order["status"] == "paid"
            and order["payment_provider"] == "free"
            and order["product_code"] == "report"
        ):
            background_tasks.add_task(
                run_order_processing,
                order_id,
            )

        # 4. 주문 응답
        return {
            "order_id": order_id,
            "product_code": order["product_code"],
            "buyer_name": order.get("buyer_name"),
            "report_id": order["report_id"],
            "amount": order["amount"],
            "currency": order["currency"],
            "status": order["status"],
            "payment_provider": order["payment_provider"],
            "processing_status": order["processing_status"],
            "current_step": order["current_step"],
            "access_token": access_token,
            "message": (
                "결제를 진행해 주세요."
                if order["status"] == "pending"
                else "주문이 접수되었습니다."
            ),
        }

    except ValueError as exc:

        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    except NotImplementedError as exc:

        raise HTTPException(
            status_code=501,
            detail="지원하지 않는 결제 방식입니다.",
        ) from exc

    except Exception as exc:

        logger.exception("[ORDER] Order creation failed")

        raise HTTPException(
            status_code=500,
            detail="주문 생성 중 오류가 발생했습니다.",
        ) from exc


# ---------------------------------
# Get Order Status
# GET /api/orders/{order_id}
# ---------------------------------

@router.get(
    "/{order_id}",
    response_model=OrderStatusResponse,
)
async def get_order_status(
    order_id: UUID,
    response: Response,
    credentials: HTTPAuthorizationCredentials | None = Depends(
        security
    ),
):

    response.headers["Cache-Control"] = "no-store"

    # 1. Access Token 확인
    if credentials is None:

        raise HTTPException(
            status_code=401,
            detail="주문 조회 인증 정보가 필요합니다.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = credentials.credentials

    try:

        # 2. 주문 정보 조회
        order = await asyncio.to_thread(
            get_order,
            str(order_id),
        )

        # 3. 주문 조회 권한 검증
        if not order or not verify_order_access_token(
            order,
            access_token,
        ):

            raise HTTPException(
                status_code=404,
                detail="주문 정보를 찾을 수 없습니다.",
            )

 
        # 4. 주문 처리 상태 확인
        product_code = order["product_code"]
        processing_status = order["processing_status"]
        current_step = order["current_step"]

        delivery_status = None
        file_name = None
        download_url = None

        message = (
            STEP_MESSAGES.get(
                current_step,
                "리포트를 처리하고 있습니다.",
            )
            if product_code == "report"
            else "서비스 주문을 처리하고 있습니다."
        )

        # 5. 주문 처리 대기
        if processing_status == "pending":

            if order["status"] == "pending":
                message = "결제 대기 중입니다."
            else:
                message = "주문이 접수되었습니다."

        # 6. 주문 처리 실패
        elif processing_status == "failed":

            message = (
                "주문 처리 중 오류가 발생했습니다. "
                "고객지원에 문의해 주세요."
            )

        # 7. 주문 처리 완료
        elif processing_status == "completed":

            if product_code == "report":

                report = await asyncio.to_thread(
                    get_report,
                    str(order["report_id"]),
                )

                if not report or not report.get("storage_path"):

                    raise HTTPException(
                        status_code=500,
                        detail="리포트 파일 정보를 확인할 수 없습니다.",
                    )

                delivery_status = "sent"
                file_name = report.get("file_name")

                download_url = await asyncio.to_thread(
                    create_download_url,
                    report["storage_path"],
                )

                message = (
                    "리포트 생성 및 이메일 발송이 완료되었습니다."
                )

            else:

                message = "서비스 주문 처리가 완료되었습니다."


        # 8. 주문 상태 응답
        return {
            "order_id": order["id"],
            "product_code": order["product_code"],
            "buyer_name": order.get("buyer_name"),
            "report_id": order["report_id"],  
            "status": order["status"],
            "processing_status": processing_status,
            "current_step": current_step,
            "delivery_status": delivery_status,
            "file_name": file_name,
            "download_url": download_url,
            "completed_at": order.get("completed_at"),
            "message": message,
        }

    except HTTPException:

        raise

    except Exception as exc:

        logger.exception(
            "[ORDER] Status lookup failed: %s",
            order_id,
        )

        raise HTTPException(
            status_code=500,
            detail="주문 상태 조회 중 오류가 발생했습니다.",
        ) from exc