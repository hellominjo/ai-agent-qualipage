"""Order request and response schemas."""

from uuid import UUID
from pydantic import BaseModel, EmailStr

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


# ---------------------------------
# Processing Status
# ---------------------------------

ProcessingStatus = Literal[
    "pending",
    "processing",
    "completed",
    "failed"
]


# ---------------------------------
# Order Request
# ---------------------------------

class OrderRequest(BaseModel):

    report_id: UUID
    email: EmailStr


# ---------------------------------
# Order Response
# ---------------------------------

class OrderResponse(BaseModel):

    order_id: UUID
    report_id: UUID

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
    report_id: UUID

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