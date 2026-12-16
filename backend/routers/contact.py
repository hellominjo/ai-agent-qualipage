import asyncio
import logging

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr, Field, ConfigDict

from services.email import send_contact_email

router = APIRouter(
    prefix="/api/contact",
    tags=["Contact"],
)

logger = logging.getLogger(__name__)

CATEGORIES = {
    "service": "서비스 이용 문의",
    "report": "진단 및 리포트 문의",
    "payment": "결제 및 환불 문의",
    "care": "홈페이지 관리 문의",
    "fix": "홈페이지 오류 수정 문의",
    "optimization": "홈페이지 최적화 문의",
    "build": "홈페이지 제작 문의",
    "other": "기타 문의",
}


class ContactRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    category: str
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr = Field(max_length=254)
    message: str = Field(min_length=1, max_length=2000)
    agreed: bool


@router.post("")
async def create_contact(request: ContactRequest):

    if request.category not in CATEGORIES:
        raise HTTPException(
            status_code=400,
            detail="문의 종류를 확인해 주세요.",
        )

    if not request.agreed:
        raise HTTPException(
            status_code=400,
            detail="개인정보 수집 및 이용에 동의해 주세요.",
        )

    try:
        await asyncio.to_thread(
            send_contact_email,
            category=CATEGORIES[request.category],
            name=request.name,
            email=str(request.email),
            message=request.message,
        )

        return {
            "status": "sent",
            "message": "문의가 정상적으로 접수되었습니다.",
        }

    except Exception as exc:
        logger.error(
            "Contact email failed: %s",
            type(exc).__name__,
        )

        raise HTTPException(
            status_code=500,
            detail="문의 발송에 실패했습니다. 다시 시도해 주세요.",
        ) from exc