"""Vibe coding API and network inspection."""

API_RESOURCE_TYPES = {"xhr", "fetch"}


def unique_requests(items: list) -> list:

    results = {}

    for item in items:

        key = (
            item.get("url"),
            item.get("method"),
            item.get("resource_type"),
            item.get("status"),
            item.get("error")
        )

        results[key] = item

    return list(results.values())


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


def analyze_network(browser: dict) -> dict:

    api = browser.get("api") or {}

    raw_network_errors = browser.get("network_errors")
    raw_failed_requests = browser.get("failed_requests")

    measured = (
        isinstance(raw_network_errors, list)
        and isinstance(raw_failed_requests, list)
    )

    if not measured:

        return {
            "category": "network",
            "status": "unmeasured",
            "score": None,
            "metrics": {},
            "issues": []
        }

    api_observed = api.get("observed") is True

    api_request_count = api.get("request_count", 0)
    api_success_count = api.get("success_count", 0)
    api_pending_count = api.get("pending_count", 0)

    average_response_time = api.get(
        "average_response_time_ms"
    )

    # -------------------------
    # API HTTP Errors
    # -------------------------

    api_http_errors = unique_requests([
        item
        for item in raw_network_errors
        if item.get("resource_type")
        in API_RESOURCE_TYPES
    ])

    api_server_errors = [
        item for item in api_http_errors
        if item.get("status", 0) >= 500
    ]

    api_client_errors = [
        item for item in api_http_errors
        if 400 <= item.get("status", 0) < 500
    ]

    # -------------------------
    # API Failed Requests
    # -------------------------

    api_failed_requests = unique_requests([
        item
        for item in raw_failed_requests
        if item.get("resource_type")
        in API_RESOURCE_TYPES
        and "ERR_ABORTED" not in str(
            item.get("error", "")
        )
    ])

    # -------------------------
    # General Network Errors
    # -------------------------

    network_errors = unique_requests([
        item
        for item in raw_network_errors
        if item.get("resource_type")
        not in API_RESOURCE_TYPES
        and item.get("resource_type") != "document"
    ])

    failed_requests = unique_requests([
        item
        for item in raw_failed_requests
        if item.get("resource_type")
        not in API_RESOURCE_TYPES
        and item.get("resource_type") != "document"
        and "ERR_ABORTED" not in str(
            item.get("error", "")
        )
    ])

    score = 100
    issues = []

    # -------------------------
    # API Server Errors
    # -------------------------

    if api_server_errors:

        score -= len(api_server_errors) * 25

        issues.append(create_issue(
            priority="P1",
            title="API 서버 응답 오류",
            user_title="서비스 서버 연결에 문제가 있어요",
            evidence=(
                f"HTTP 5xx 오류 "
                f"{len(api_server_errors)}건"
            ),
            description=(
                "API 요청에서 서버 오류 응답이 "
                "확인되었습니다."
            ),
            user_impact=(
                "데이터 조회 또는 서비스의 일부 기능을 "
                "이용하지 못할 수 있습니다."
            ),
            details=api_server_errors[:20]
        ))

    # -------------------------
    # API Client Errors
    # -------------------------

    if api_client_errors:

        score -= len(api_client_errors) * 15

        issues.append(create_issue(
            priority="P2",
            title="API 요청 응답 오류",
            user_title="일부 기능의 연결 상태를 확인해 주세요",
            evidence=(
                f"HTTP 4xx 오류 "
                f"{len(api_client_errors)}건"
            ),
            description=(
                "API 요청에서 잘못된 요청, "
                "접근 제한 또는 리소스 없음 등의 "
                "응답이 확인되었습니다."
            ),
            user_impact=(
                "일부 데이터나 기능에 접근하지 "
                "못할 수 있습니다."
            ),
            details=api_client_errors[:20]
        ))

    # -------------------------
    # API Connection Failures
    # -------------------------

    if api_failed_requests:

        score -= len(api_failed_requests) * 20

        issues.append(create_issue(
            priority="P1",
            title="API 네트워크 요청 실패",
            user_title="서비스 데이터 연결이 실패했어요",
            evidence=(
                f"API 요청 실패 "
                f"{len(api_failed_requests)}건"
            ),
            description=(
                "일부 API 요청이 정상적인 HTTP "
                "응답을 받지 못했습니다."
            ),
            user_impact=(
                "데이터가 표시되지 않거나 "
                "일부 기능이 작동하지 않을 수 있습니다."
            ),
            details=api_failed_requests[:20]
        ))

    # -------------------------
    # Resource HTTP Errors
    # -------------------------

    if network_errors:

        score -= len(network_errors) * 5

        issues.append(create_issue(
            priority="P2",
            title="웹 리소스 응답 오류",
            user_title="일부 화면 요소를 불러오지 못했어요",
            evidence=(
                f"리소스 HTTP 오류 "
                f"{len(network_errors)}건"
            ),
            description=(
                "이미지, 스크립트, 스타일 등 "
                "일부 리소스에서 오류 응답이 확인되었습니다."
            ),
            user_impact=(
                "화면이 정상적으로 표시되지 "
                "않을 수 있습니다."
            ),
            details=network_errors[:20]
        ))

    # -------------------------
    # Resource Request Failures
    # -------------------------

    if failed_requests:

        score -= len(failed_requests) * 5

        issues.append(create_issue(
            priority="P2",
            title="웹 리소스 요청 실패",
            user_title="일부 리소스의 연결이 불안정해요",
            evidence=(
                f"리소스 요청 실패 "
                f"{len(failed_requests)}건"
            ),
            description=(
                "일부 웹 리소스 요청이 "
                "정상적으로 완료되지 않았습니다."
            ),
            user_impact=(
                "화면이나 기능의 일부가 "
                "정상적으로 제공되지 않을 수 있습니다."
            ),
            details=failed_requests[:20]
        ))

    # -------------------------
    # API Response Time
    # -------------------------

    if isinstance(average_response_time, (int, float)):

        penalty = 0

        if average_response_time >= 3000:
            penalty = 20

        elif average_response_time >= 2000:
            penalty = 10

        elif average_response_time >= 1000:
            penalty = 5

        if penalty:

            score -= penalty

            issues.append(create_issue(
                priority="P2",
                title="API 응답 지연",
                user_title="데이터를 불러오는 시간이 길어요",
                evidence=(
                    f"평균 응답 시간 "
                    f"{average_response_time / 1000:.2f}초"
                ),
                description=(
                    "관찰된 API 요청의 평균 "
                    "완료 시간이 길게 측정되었습니다."
                ),
                user_impact=(
                    "사용자가 데이터를 확인하기까지 "
                    "오래 기다릴 수 있습니다."
                )
            ))

    # -------------------------
    # Measurement Status
    # -------------------------

    status = (
        "measured"
        if api_observed and api_pending_count == 0
        else "partial"
    )

    api_error_count = (
        len(api_http_errors)
        + len(api_failed_requests)
        if api_observed
        else None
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
        "category": "network",
        "status": status,
        "scope": "initial_page",

        "score": (
            score
            if status == "measured"
            else None
        ),

        "observed_score": score,

        "metrics": {
            "api_observed": api_observed,
            "api_request_count": api_request_count,
            "api_success_count": api_success_count,
            "api_pending_count": api_pending_count,
            "api_error_count": api_error_count,

            "api_server_error_count": len(
                api_server_errors
            ),

            "api_client_error_count": len(
                api_client_errors
            ),

            "api_failed_count": len(
                api_failed_requests
            ),

            "average_response_time_ms":
                average_response_time,

            "network_error_count": len(
                network_errors
            ),

            "failed_request_count": len(
                failed_requests
            )
        },

        "issues": issues
    }