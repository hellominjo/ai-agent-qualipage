
"""Order request and response schemas."""

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, model_validator


# ---------------------------------
# Processing Status
# ---------------------------------

ProcessingStatus = Literal[
    "pending",
    "processing",
    "completed",
    "failed",
]


# ---------------------------------
# Product Code
# ---------------------------------

ProductCode = Literal[
    "report",
    "care_monthly",
    "care_yearly",
    "fix",
    "optimization",
    "build",
]


# ---------------------------------
# Order Request
# ---------------------------------

class OrderRequest(BaseModel):

    product_code: ProductCode = "report"
    report_id: UUID | None = None
    email: EmailStr
    amount: int | None = Field(default=None, gt=0)
    buyer_name: str | None = Field(
        default=None,
        min_length=1,
        max_length=100
    )

    @model_validator(mode="after")
    def validate_report_id(self):

        if self.product_code == "report" and self.report_id is None:
            raise ValueError(
                "리포트 상품은 report_id가 필요합니다."
            )

        if self.product_code != "report" and self.report_id is not None:
            raise ValueError(
                "일반 상품은 report_id가 필요하지 않습니다."
            )

        return self


# ---------------------------------
# Order Response
# ---------------------------------

class OrderResponse(BaseModel):

    order_id: UUID
    product_code: ProductCode
    report_id: UUID | None = None
    buyer_name: str | None = None

    amount: int
    currency: str

    status: str
    payment_provider: str

    message: str

    # Order Processing
    processing_status: ProcessingStatus = "pending"

    current_step: int = Field(
        default=0,
        ge=0,
        le=5
    )

    # Order Access Token
    access_token: str | None = None


# ---------------------------------
# Order Status Response
# ---------------------------------

class OrderStatusResponse(BaseModel):

    order_id: UUID
    product_code: ProductCode
    report_id: UUID | None = None
    buyer_name: str | None = None

    # Payment
    status: str

    # Processing
    processing_status: ProcessingStatus

    current_step: int = Field(
        ge=0,
        le=5
    )

    # Delivery
    delivery_status: Literal[
        "pending",
        "sending",
        "sent",
        "failed"
    ] | None = None

    # Report Download
    file_name: str | None = None
    download_url: str | None = None

    # Completion
    completed_at: datetime | None = None

    message: str
