from typing import Literal
from pydantic import BaseModel, Field


from typing import Literal
from pydantic import BaseModel, Field


# Premium - 진단 스키마
class AuditIssue(BaseModel):

    category: Literal[
        "performance",
        "seo",
        "accessibility",
        "best_practices",
        "ux",
        "functionality",
    ]

    priority: Literal["P1", "P2", "P3"]

    title: str

    evidence: str

    description: str

    root_cause: str | None = None

    user_impact: str | None = None

    business_impact: str

    solution: str

    solution_steps: list[str] = Field(
        default_factory=list
    )

    difficulty: Literal[
        "easy",
        "medium",
        "hard",
    ]

    coding_prompt: str

    validation_steps: list[str] = Field(
        default_factory=list
    )


class AIAnalysis(BaseModel):

    summary: str

    strengths: list[str]

    issues: list[AuditIssue]

    quick_wins: list[str]

    improvement_roadmap: list[str]

    limitations: list[str] = Field(
        default_factory=list
    )

class BoundingBox(BaseModel):
    x: float = Field(ge=0, le=1)
    y: float = Field(ge=0, le=1)
    width: float = Field(gt=0, le=1)
    height: float = Field(gt=0, le=1)

class VisionIssue(BaseModel):
    category: str
    priority: Literal["P1", "P2", "P3"]

    title: str
    evidence: str
    solution: str
    coding_prompt: str

    location: str | None = None
    user_impact: str | None = None
    as_is: str | None = None
    to_be: str | None = None
    
    validation_steps: list[str] = Field(
        default_factory=list
    )

   # 신규 추가
    bounding_box: BoundingBox | None = None

class VisionAnalysis(BaseModel):

    summary: str

    strengths: list[str] = Field(
        default_factory=list
    )

    issues: list[VisionIssue] = Field(
        default_factory=list,
        max_length=3
    )

    limitations: list[str] = Field(
        default_factory=list
    )

# Prompt - Master
class MasterPrompt(BaseModel):

    title: str

    # objective: str

    # priority_tasks: list[str] = Field(
    #     default_factory=list
    # )

    # constraints: list[str] = Field(
    #     default_factory=list
    # )

    # validation_steps: list[str] = Field(
    #     default_factory=list
    # )

    prompt: str


# BoundingBOx
class BoundingBox(BaseModel):

    x: float = Field(ge=0, le=1)
    y: float = Field(ge=0, le=1)

    width: float = Field(gt=0, le=1)
    height: float = Field(gt=0, le=1)