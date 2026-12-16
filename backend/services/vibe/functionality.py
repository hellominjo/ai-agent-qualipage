"""Vibe coding functionality inspection."""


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
        "category": "functionality",
        "priority": priority,
        "title": title,
        "user_title": user_title,
        "evidence": evidence,
        "description": description,
        "user_impact": user_impact,
        "details": details or []
    }


def analyze_functionality(browser: dict) -> dict:

    functionality = browser.get("functionality")

    required_fields = [
        "link_count",
        "internal_link_count",
        "external_link_count",
        "placeholder_link_count",
        "button_count",
        "disabled_button_count",
        "input_count",
        "form_count"
    ]

    measured = (
        isinstance(functionality, dict)
        and all(
            type(functionality.get(key)) is int
            and functionality[key] >= 0
            for key in required_fields
        )
    )

    if not measured:

        return {
            "category": "functionality",
            "status": "unmeasured",
            "scope": "initial_page",
            "score": None,
            "observed_score": None,
            "metrics": {},
            "issues": []
        }

    # -------------------------
    # Functionality Metrics
    # -------------------------

    link_count = functionality["link_count"]

    internal_link_count = functionality[
        "internal_link_count"
    ]

    external_link_count = functionality[
        "external_link_count"
    ]

    placeholder_link_count = functionality[
        "placeholder_link_count"
    ]

    button_count = functionality["button_count"]

    disabled_button_count = functionality[
        "disabled_button_count"
    ]

    input_count = functionality["input_count"]

    form_count = functionality["form_count"]

    interaction_tested = (
        functionality.get("interaction_tested")
        is True
    )

    link_destinations_tested = (
        functionality.get("link_destinations_tested")
        is True
    )

    # -------------------------
    # Score
    # -------------------------

    score = 100

    issues = []

    observations = []

    # -------------------------
    # Placeholder Links
    # -------------------------

    if placeholder_link_count > 0:

        penalty = min(
            placeholder_link_count * 5,
            30
        )

        score -= penalty

        issues.append(create_issue(
            priority="P3",
            title="임시 링크 연결 상태 확인",
            user_title=(
                "일부 링크의 연결 상태를 확인해 주세요"
            ),
            evidence=(
                f"빈 주소 또는 # 링크 "
                f"{placeholder_link_count}개 발견"
            ),
            description=(
                "이동 주소가 비어 있거나 임시 주소로 "
                "설정된 링크가 발견되었습니다. "
                "JavaScript 이벤트를 사용하는 "
                "정상적인 링크일 수도 있습니다."
            ),
            user_impact=(
                "연결 기능이 구현되지 않은 경우 "
                "사용자가 원하는 화면으로 "
                "이동하지 못할 수 있습니다."
            ),
            details=[{
                "placeholder_link_count":
                    placeholder_link_count,
                "verification_required": True
            }]
        ))

    # -------------------------
    # Disabled Buttons
    # -------------------------

    if disabled_button_count > 0:

        observations.append({
            "type": "disabled_buttons",
            "count": disabled_button_count,
            "message": (
                f"비활성화된 버튼 "
                f"{disabled_button_count}개가 "
                "관찰되었습니다. "
                "입력 조건에 따른 정상 상태일 수 있습니다."
            )
        })

    # -------------------------
    # Input Forms
    # -------------------------

    if input_count > 0:

        observations.append({
            "type": "input_elements",
            "count": input_count,
            "message": (
                f"입력 요소 {input_count}개가 "
                "확인되었습니다. "
                "입력 검증 및 제출 기능은 "
                "별도 확인이 필요합니다."
            )
        })

    # -------------------------
    # Inspection Limitations
    # -------------------------

    limitations = [
        "초기 화면에 표시된 HTML 요소를 기준으로 평가합니다."
    ]

    if not interaction_tested:

        limitations.append(
            "버튼 클릭 및 폼 제출 기능은 "
            "검증하지 않았습니다."
        )

    if not link_destinations_tested:

        limitations.append(
            "링크 목적지의 정상 응답 여부는 "
            "검증하지 않았습니다."
        )

    score = max(0, min(100, score))

    # 현재 수집 데이터에는 실제 기능 테스트의
    # 성공 및 실패 결과가 없으므로
    # 확정 점수를 반환하지 않습니다.

    return {
        "category": "functionality",
        "status": "partial",
        "scope": "initial_page",

        "score": None,

        "observed_score": score,

        "metrics": {
            "link_count": link_count,

            "internal_link_count":
                internal_link_count,

            "external_link_count":
                external_link_count,

            "placeholder_link_count":
                placeholder_link_count,

            "button_count": button_count,

            "disabled_button_count":
                disabled_button_count,

            "input_count": input_count,

            "form_count": form_count,

            "interaction_tested":
                interaction_tested,

            "link_destinations_tested":
                link_destinations_tested
        },

        "observations": observations,

        "limitations": limitations,

        "issues": issues
    }