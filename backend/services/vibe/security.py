"""Vibe coding security and deployment inspection."""


SECURITY_HEADER_RULES = {
    "content-security-policy": {
        "penalty": 10,
        "title": "콘텐츠 보안 정책(CSP)",
        "description": (
            "허용된 콘텐츠 및 스크립트의 "
            "실행 범위를 제한하는 정책입니다."
        )
    },

    "strict-transport-security": {
        "penalty": 10,
        "title": "HTTPS 연결 정책(HSTS)",
        "description": (
            "브라우저가 HTTPS 연결을 "
            "사용하도록 유도하는 정책입니다."
        )
    },

    "x-content-type-options": {
        "penalty": 5,
        "title": "콘텐츠 타입 보호",
        "description": (
            "브라우저의 임의 MIME 타입 "
            "해석을 제한하는 설정입니다."
        )
    },

    "x-frame-options": {
        "penalty": 5,
        "title": "외부 프레임 삽입 제한",
        "description": (
            "외부 웹사이트의 프레임 삽입을 "
            "제한하기 위한 설정입니다."
        )
    },

    "referrer-policy": {
        "penalty": 5,
        "title": "참조 정보 보호",
        "description": (
            "외부 사이트에 전달되는 참조 정보의 "
            "범위를 제한하는 정책입니다."
        )
    },

    "permissions-policy": {
        "penalty": 5,
        "title": "브라우저 권한 정책",
        "description": (
            "카메라, 마이크 등 브라우저 기능의 "
            "사용 범위를 제한하는 정책입니다."
        )
    }
}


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
        "category": "best_practices",
        "priority": priority,
        "title": title,
        "user_title": user_title,
        "evidence": evidence,
        "description": description,
        "user_impact": user_impact,
        "details": details or []
    }


def analyze_security(browser: dict) -> dict:

    security = browser.get("security")

    measured = (
        isinstance(security, dict)
        and type(security.get("https")) is bool
        and type(
            security.get("mixed_content_count")
        ) is int
        and security["mixed_content_count"] >= 0
    )

    if not measured:

        return {
            "category": "security",
            "status": "unmeasured",
            "scope": "initial_page",
            "score": None,
            "observed_score": None,
            "metrics": {},
            "issues": []
        }

    # -------------------------
    # Security Metrics
    # -------------------------

    https = security["https"]

    headers = security.get("headers") or {}

    headers_observed = (
        security.get("headers_observed") is True
    )

    mixed_content_count = security[
        "mixed_content_count"
    ]

    mixed_content = (
        security.get("mixed_content") or []
    )

    # -------------------------
    # Score
    # -------------------------

    score = 100

    issues = []

    observations = []

    missing_headers = []

    present_headers = []

    unknown_headers = []

    # -------------------------
    # HTTPS
    # -------------------------

    if not https:

        score -= 40

        issues.append(create_issue(
            priority="P1",
            title="HTTPS 미사용",
            user_title=(
                "안전한 웹사이트 연결 설정이 필요해요"
            ),
            evidence="최종 페이지가 HTTP로 연결됨",
            description=(
                "웹사이트의 연결이 HTTPS로 "
                "암호화되지 않았습니다."
            ),
            user_impact=(
                "사용자가 입력하거나 전달하는 정보가 "
                "안전하게 보호되지 않을 수 있습니다."
            )
        ))

    # -------------------------
    # Mixed Content
    # -------------------------

    if https and mixed_content_count > 0:

        score -= 20

        issues.append(create_issue(
            priority="P2",
            title="Mixed Content 요청 발견",
            user_title=(
                "일부 리소스의 연결 설정을 확인해 주세요"
            ),
            evidence=(
                f"HTTP 리소스 요청 "
                f"{mixed_content_count}건 관찰"
            ),
            description=(
                "HTTPS 페이지에서 HTTP 리소스를 "
                "요청하는 징후가 확인되었습니다."
            ),
            user_impact=(
                "브라우저가 일부 리소스를 차단하거나 "
                "안전하지 않은 연결이 발생할 수 있습니다."
            ),
            details=mixed_content[:20]
        ))

    # -------------------------
    # Security Headers
    # -------------------------

    if headers_observed:

        for key, rule in SECURITY_HEADER_RULES.items():

            value = headers.get(key)

            if value is True:

                present_headers.append(key)

            elif value is False:

                missing_headers.append(key)

                # HTTP 환경에서는 HSTS 감점 제외
                if (
                    key == "strict-transport-security"
                    and not https
                ):
                    continue

                # CSP가 있다면 Frame Options의
                # 별도 감점은 보류
                if (
                    key == "x-frame-options"
                    and headers.get(
                        "content-security-policy"
                    ) is not False
                ):
                    continue

                score -= rule["penalty"]

            else:

                unknown_headers.append(key)

        if missing_headers:

            issues.append(create_issue(
                priority="P3",
                title="기본 보안 헤더 설정 개선",
                user_title=(
                    "웹사이트의 보안 설정을 보완해 주세요"
                ),
                evidence=(
                    f"보안 헤더 "
                    f"{len(missing_headers)}개 미확인"
                ),
                description=(
                    "일부 권장 보안 응답 헤더가 "
                    "초기 페이지에서 확인되지 않았습니다."
                ),
                user_impact=(
                    "브라우저가 제공하는 추가적인 "
                    "보호 기능을 활용하지 못할 수 있습니다."
                ),
                details=[
                    {
                        "header": key,
                        "title":
                            SECURITY_HEADER_RULES[key]["title"],
                        "description":
                            SECURITY_HEADER_RULES[key]["description"]
                    }
                    for key in missing_headers
                ]
            ))

    else:

        unknown_headers = list(
            SECURITY_HEADER_RULES.keys()
        )

    # -------------------------
    # Observations
    # -------------------------

    if present_headers:

        observations.append({
            "type": "security_headers",
            "count": len(present_headers),
            "message": (
                f"보안 헤더 "
                f"{len(present_headers)}개가 "
                "확인되었습니다."
            ),
            "headers": present_headers
        })

    # -------------------------
    # Measurement Status
    # -------------------------

    status = (
        "measured"
        if headers_observed and not unknown_headers
        else "partial"
    )

    limitations = [
        "초기 페이지의 연결 및 응답 헤더를 기준으로 평가합니다.",
        "보안 헤더의 존재 여부만 검사하며 설정값은 검증하지 않습니다.",
        "인증, 접근 권한 및 데이터베이스 보안은 검증하지 않습니다.",
        "소스코드 및 서버 내부 설정은 검증하지 않습니다.",
        "Mixed Content 검사는 관찰된 요청을 기준으로 합니다.",
        "실제 보안 취약점 검사나 침투 테스트를 수행하지 않습니다."
    ]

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
        "category": "security",

        "status": status,

        "scope": "initial_page",

        "score": (
            score
            if status == "measured"
            else None
        ),

        "observed_score": score,

        "metrics": {
            "https": https,

            "headers_observed":
                headers_observed,

            "security_header_count":
                len(SECURITY_HEADER_RULES),

            "present_header_count":
                len(present_headers),

            "missing_header_count": (
                len(missing_headers)
                if headers_observed
                else None
            ),

            "unknown_header_count":
                len(unknown_headers),

            "present_headers":
                present_headers,

            "missing_headers":
                missing_headers,

            "unknown_headers":
                unknown_headers,

            "mixed_content_count":
                mixed_content_count
        },

        "observations": observations,

        "limitations": limitations,

        "issues": issues
    }