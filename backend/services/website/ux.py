
def analyze_ux(browser: dict):

    metadata = browser.get("metadata", {})

    checks = []

    def add_check(key, title, passed, value):
        checks.append({
            "id": key,
            "title": title,
            "status": "pass" if passed else "warning",
            "value": value
        })

    if "horizontal_overflow" in metadata:
        add_check(
            "horizontal_overflow",
            "화면 가로 스크롤",
            not metadata["horizontal_overflow"],
            metadata["horizontal_overflow"]
        )

    if "broken_image_count" in metadata:
        broken_images = metadata["broken_image_count"]

        add_check(
            "broken_images",
            "이미지 로딩 상태",
            broken_images == 0,
            broken_images
        )

    if "missing_alt_count" in metadata:
        missing_alt = metadata["missing_alt_count"]

        add_check(
            "missing_alt",
            "이미지 대체 텍스트",
            missing_alt == 0,
            missing_alt
        )

    for key, title in [
        ("console_errors", "JavaScript Console 오류"),
        ("page_errors", "JavaScript 실행 오류"),
        ("network_errors", "HTTP 응답 오류"),
        ("failed_requests", "리소스 요청 실패")
    ]:
        if key in browser:
            errors = browser[key]

            add_check(
                key,
                title,
                len(errors) == 0,
                len(errors)
            )

    return {
        "total": len(checks),
        "passed": sum(
            c["status"] == "pass"
            for c in checks
        ),
        "warnings": sum(
            c["status"] == "warning"
            for c in checks
        ),
        "checks": checks
    }
