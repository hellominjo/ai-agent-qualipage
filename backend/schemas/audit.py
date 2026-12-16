from typing import Literal
from pydantic import BaseModel, HttpUrl


class AuditRequest(BaseModel):
    url: HttpUrl
    mobile: bool = True
    audit_type: Literal["website", "vibe"] = "website"