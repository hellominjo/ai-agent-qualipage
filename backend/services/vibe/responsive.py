"""Vibe coding responsive layout inspection."""


def create_issue(
    priority: str,
    title: str,
    user_title: str,
    evidence: str,
    description: str,
    user_impact: str,
    details=None
):

    return {
        "category": "ux",
        "priority": priority,
        "title": title,
        "user_title": user_title,
        "evidence": evidence,
        "description": description,
        "user_impact": user_impact,
        "details": details or []
    }


def analyze_responsive(browser: dict) -> dict:

    responsive = browser.get("responsive")
    metadata = browser.get("metadata") or {}

    device = browser.get("device")

    required_fields = [
        "viewport_width",
        "viewport_height",
        "document_width",
        "overflow_element_count"
    ]

    measured = (
        isinstance(responsive, dict)
        and all(
            type(responsive.get(key)) is int
            and responsive[key] >= 0
            for key in required_fields
        )
        and responsive["viewport_width"] > 0
        and responsive["viewport_height"] > 0
        and responsive["document_width"] > 0
        and type(
            responsive.get("horizontal_overflow")
        ) is bool
        and device in ("mobile", "desktop")
    )

    if not measured:

        return {
            "category": "responsive",
            "status": "unmeasured",
            "scope": "initial_page",
            "score": None,
            "observed_score": None,
            "metrics": {},
            "issues": []
        }

    # -------------------------
    # Responsive Metrics
    # -------------------------

    viewport_width = responsive["viewport_width"]

    viewport_height = responsive["viewport_height"]

    document_width = responsive["document_width"]

    horizontal_overflow = responsive[
        "horizontal_overflow"
    ]

    overflow_element_count = responsive[
        "overflow_element_count"
    ]

    overflow_elements = (
        responsive.get("overflow_elements") or []
    )

    viewport_meta = metadata.get("viewport")

    viewport_measured = "viewport" in metadata

    viewport_configured = (
        bool(viewport_meta)
        if viewport_measured
        else None
    )

    overflow_pixels = max(
        0,
        document_width - viewport_width
    )

    overflow_ratio = round(
        overflow_pixels / viewport_width * 100,
        2
    )

    # -------------------------
    # Score
    # -------------------------

    score = 100

    issues = []

    observations = []

    # -------------------------
    # Mobile Viewport
    # -------------------------

    if (
        device == "mobile"
        and viewport_configured is False
    ):

        score -= 20

        issues.append(create_issue(
            priority="P2",
            title="모바일 Viewport 미설정",
            user_title=(
                "모바일 화면 설정을 개선해 주세요"
            ),
            evidence=(
                "Viewport 메타 태그가 "
                "설정되지 않았습니다."
            ),
            description=(
                "모바일 기기의 화면 크기에 맞게 "
                "페이지를 표시하기 위한 "
                "Viewport 설정이 확인되지 않았습니다."
            ),
            user_impact=(
                "모바일에서 글자가 작게 표시되거나 "
                "화면을 확대해야 할 수 있습니다."
            )
        ))

    # -------------------------
    # Horizontal Overflow
    # -------------------------

    if horizontal_overflow:

        score -= 30

        if overflow_ratio >= 25:

            score -= 20

        elif overflow_ratio >= 10:

            score -= 10

        issues.append(create_issue(
            priority=(
                "P1"
                if overflow_ratio >= 10
                else "P2"
            ),
            title="가로 화면 넘침 발생",
            user_title=(
                "화면이 기기 너비를 벗어나고 있어요"
            ),
            evidence=(
                f"화면 너비 {viewport_width}px, "
                f"문서 너비 {document_width}px, "
                f"초과 너비 {overflow_pixels}px "
                f"({overflow_ratio}%)"
            ),
            description=(
                "문서가 현재 기기의 화면 너비보다 "
                "넓게 표시되고 있습니다."
            ),
            user_impact=(
                "사용자가 화면을 좌우로 이동해야 하거나 "
                "일부 콘텐츠를 보기 어려울 수 있습니다."
            ),
            details=overflow_elements[:20]
        ))

    # -------------------------
    # Overflow Elements
    # -------------------------

    if overflow_element_count > 0:

        observations.append({
            "type": "overflow_elements",
            "count": overflow_element_count,
            "message": (
                f"화면 너비를 벗어나는 요소 "
                f"{overflow_element_count}개가 "
                "관찰되었습니다. "
                "캐러셀 또는 숨겨진 메뉴 등 "
                "의도된 UI 구성일 수 있습니다."
            ),
            "elements": overflow_elements[:20]
        })

    # -------------------------
    # Measurement Limitations
    # -------------------------

    limitations = [
        "선택한 기기의 초기 화면을 기준으로 평가합니다.",
        "다른 화면 크기에서의 반응형 동작은 검증하지 않았습니다.",
        "버튼 클릭 이후 레이아웃 변화는 검증하지 않았습니다.",
        "텍스트 잘림 및 터치 영역 크기는 별도 확인이 필요합니다."
    ]

    status = "measured"

    if (
        device == "mobile"
        and not viewport_measured
    ):

        status = "partial"

        limitations.append(
            "Viewport 설정 데이터를 "
            "수집하지 못했습니다."
        )

    score = max(0, min(100, score))

    priority_order = {
        "P1": 0,
        "P2": 1,
        "P3": 2
    }

    issues.sort(
        key=lambda item:
        priority_order.get(item["priority"], 3)
    )

    return {
        "category": "responsive",

        "status": status,

        "scope": "initial_page",

        "score": (
            score
            if status == "measured"
            else None
        ),

        "observed_score": score,

        "metrics": {
            "device": device,

            "viewport_width": viewport_width,

            "viewport_height": viewport_height,

            "document_width": document_width,

            "viewport_configured":
                viewport_configured,

            "horizontal_overflow":
                horizontal_overflow,

            "overflow_pixels":
                overflow_pixels,

            "overflow_ratio":
                overflow_ratio,

            "overflow_element_count":
                overflow_element_count,

            "multi_viewport_tested": False
        },

        "observations": observations,

        "limitations": limitations,

        "issues": issues
    }