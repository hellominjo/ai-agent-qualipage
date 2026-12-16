"""Vibe coding runtime stability inspection."""


def unique_errors(errors: list) -> list:

    return list(dict.fromkeys(
        str(error).strip()
        for error in errors
        if str(error).strip()
    ))


def analyze_runtime(browser: dict) -> dict:

    raw_page_errors = browser.get("page_errors")
    raw_console_errors = browser.get("console_errors")

    status_code = browser.get("status_code")

    measured = (
        isinstance(raw_page_errors, list)
        and isinstance(raw_console_errors, list)
        and isinstance(status_code, int)
    )

    if not measured:

        return {
            "category": "runtime",
            "status": "unmeasured",
            "score": None,
            "metrics": {
                "page_error_count": None,
                "console_error_count": None,
                "status_code": status_code
            },
            "issues": []
        }

    page_errors = unique_errors(
        raw_page_errors
    )

    console_errors = unique_errors(
        raw_console_errors
    )

    # 동일한 오류의 중복 감점 방지
    console_errors = [
        error for error in console_errors
        if error not in page_errors
    ]

    page_error_count = len(page_errors)
    console_error_count = len(console_errors)

    score = 100

    issues = []

    # -------------------------
    # JavaScript Runtime Error
    # -------------------------

    if page_error_count > 0:

        score -= page_error_count * 20

        issues.append({
            "category": "functionality",
            "priority": "P1",
            "title": "JavaScript 실행 오류",
            "user_title": "서비스 실행 오류가 발견되었어요",
            "evidence": (
                f"JavaScript 실행 오류 "
                f"{page_error_count}건"
            ),
            "description": (
                "일부 화면이나 기능이 "
                "정상적으로 실행되지 않을 수 있습니다."
            ),
            "user_impact": (
                "서비스 이용 중 화면이 멈추거나 "
                "일부 기능이 작동하지 않을 수 있습니다."
            ),
            "details": page_errors[:20]
        })

    # -------------------------
    # Console Error
    # -------------------------

    if console_error_count > 0:

        score -= console_error_count * 5

        issues.append({
            "category": "functionality",
            "priority": "P2",
            "title": "브라우저 Console 오류",
            "user_title": "서비스 안정성 개선이 필요해요",
            "evidence": (
                f"Console 오류 "
                f"{console_error_count}건"
            ),
            "description": (
                "브라우저에서 오류 메시지가 "
                "발생했습니다."
            ),
            "user_impact": (
                "일부 기능이나 외부 리소스의 "
                "정상 작동 여부를 확인해야 합니다."
            ),
            "details": console_errors[:20]
        })

    # -------------------------
    # HTTP Status
    # -------------------------

    if status_code >= 400:

        score -= (
            60 if status_code >= 500 else 40
        )

        issues.append({
            "category": "functionality",
            "priority": "P1",
            "title": "초기 페이지 응답 오류",
            "user_title": "페이지 접속에 문제가 있어요",
            "evidence": f"HTTP {status_code}",
            "description": (
                "초기 페이지에서 HTTP 오류 "
                "응답이 확인되었습니다."
            ),
            "user_impact": (
                "사용자가 서비스에 정상적으로 "
                "접속하지 못할 수 있습니다."
            )
        })

    score = max(0, min(100, score))

    return {
        "category": "runtime",
        "status": "measured",
        "scope": "initial_page",
        "score": score,
        "metrics": {
            "page_error_count": page_error_count,
            "console_error_count": console_error_count,
            "status_code": status_code
        },
        "issues": issues
    }