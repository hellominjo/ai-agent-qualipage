"""SEO data collection and analysis."""

def analyze_seo(metadata: dict):

    checks = []

    def add_check(key, title, passed, value):
        checks.append({
            "id": key,
            "title": title,
            "status": "pass" if passed else "warning",
            "value": value
        })

    title = metadata.get("title") or ""
    description = metadata.get("description") or ""
    h1 = metadata.get("h1") or []
    canonical = metadata.get("canonical")
    viewport = metadata.get("viewport")

    add_check(
        "title",
        "페이지 제목 설정",
        bool(title.strip()),
        title
    )

    add_check(
        "description",
        "메타 설명 설정",
        bool(description.strip()),
        description
    )

    add_check(
        "h1",
        "H1 태그 설정",
        len(h1) >= 1,
        h1
    )

    add_check(
        "canonical",
        "Canonical URL 설정",
        bool(canonical),
        canonical
    )

    add_check(
        "viewport",
        "모바일 Viewport 설정",
        bool(viewport),
        viewport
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
