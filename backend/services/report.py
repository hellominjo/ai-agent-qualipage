"""Rule-based free audit report generation."""

from uuid import uuid4
from datetime import datetime, timezone


PRIORITY_ORDER = {
    "P1": 0,
    "P2": 1,
    "P3": 2
}

VIBE_WEIGHTS = {
    "runtime": 20,
    "network": 20,
    "functionality": 20,
    "responsive": 15,
    "performance": 15,
    "security": 10
}

def create_issue(
    category,
    priority,
    title,
    evidence,
    description
):
    return {
        "category": category,
        "priority": priority,
        "title": title,
        "evidence": evidence,
        "description": description,
        "user_title": title,
        "user_impact": description
    }


def get_score(scores, key):
    value = scores.get(key)

    if value is None:
        value = scores.get(key.replace("-", "_"))

    if not isinstance(value, (int, float)):
        return None

    return max(0, min(100, value))


# ==========================================
# Website Score
# ==========================================

def calculate_website_score(audit: dict):

    scores = audit.get("scores") or {}

    values = [
        get_score(scores, "performance"),
        get_score(scores, "accessibility"),
        get_score(scores, "best-practices"),
        get_score(scores, "seo")
    ]

    if any(value is None for value in values):
        return None

    return round(sum(values) / len(values))


# ==========================================
# Vibe Coding Metrics
# ==========================================

def extract_vibe_metrics(audit: dict):

    browser = audit.get("browser") or {}

    metadata = browser.get("metadata") or {}

    api = browser.get("api") or {}

    vibe = audit.get("vibe") or {}

    runtime = (
        vibe.get("runtime") or {}
    ).get("metrics") or {}

    network = (
        vibe.get("network") or {}
    ).get("metrics") or {}

    functionality = (
        vibe.get("functionality") or {}
    ).get("metrics") or {}

    responsive = (
        vibe.get("responsive") or {}
    ).get("metrics") or {}

    security = (
        vibe.get("security") or {}
    ).get("metrics") or {}

    def count_items(value):

        return (
            len(value)
            if isinstance(value, list)
            else None
        )

    return {
        # Existing Frontend Fields

        "page_errors":
            runtime.get("page_error_count"),

        "console_errors":
            runtime.get("console_error_count"),

        "api_errors":
            network.get("api_error_count"),

        "network_errors":
            count_items(
                browser.get("network_errors")
            ),

        "failed_requests":
            count_items(
                browser.get("failed_requests")
            ),

        "broken_images":
            metadata.get("broken_image_count"),

        "horizontal_overflow":
            metadata.get("horizontal_overflow"),

        # Additional Vibe Fields

        "api_observed":
            api.get("observed"),

        "api_request_count":
            api.get("request_count"),

        "api_success_count":
            api.get("success_count"),

        "api_pending_count":
            api.get("pending_count"),

        "average_response_time_ms":
            api.get("average_response_time_ms"),

        "link_count":
            functionality.get("link_count"),

        "placeholder_link_count":
            functionality.get("placeholder_link_count"),

        "button_count":
            functionality.get("button_count"),

        "input_count":
            functionality.get("input_count"),

        "interaction_tested":
            functionality.get("interaction_tested"),

        "viewport_width":
            responsive.get("viewport_width"),

        "document_width":
            responsive.get("document_width"),

        "overflow_element_count":
            responsive.get("overflow_element_count"),

        "https":
            security.get("https"),

        "missing_security_headers":
            security.get("missing_header_count"),

        "mixed_content_count":
            security.get("mixed_content_count")
    }


# ==========================================
# Vibe Coding Score
# ==========================================

def calculate_vibe_score(audit: dict):

    vibe = audit.get("vibe") or {}

    weighted_score = 0

    measured_weight = 0

    measured_categories = []

    partial_categories = []

    unmeasured_categories = []

    for category, weight in VIBE_WEIGHTS.items():

        result = vibe.get(category) or {}

        score = result.get("score")

        status = result.get("status")

        if (
            status == "measured"
            and type(score) in (int, float)
            and 0 <= score <= 100
        ):

            weighted_score += score * weight

            measured_weight += weight

            measured_categories.append(category)

        elif status == "partial":

            partial_categories.append(category)

        else:

            unmeasured_categories.append(category)

    observed_health_score = (
        round(weighted_score / measured_weight)
        if measured_weight > 0
        else None
    )

    health_score = (
        observed_health_score
        if measured_weight == 100
        else None
    )

    return {
        "health_score": health_score,

        "observed_health_score":
            observed_health_score,

        "coverage": measured_weight,

        "measured_categories":
            measured_categories,

        "partial_categories":
            partial_categories,

        "unmeasured_categories":
            unmeasured_categories
    }


# ==========================================
# Website Issues
# ==========================================

def extract_website_issues(audit: dict):

    scores = audit.get("scores") or {}
    browser = audit.get("browser") or {}
    metadata = browser.get("metadata") or {}

    issues = []

    performance = get_score(scores, "performance")
    accessibility = get_score(scores, "accessibility")
    best_practices = get_score(scores, "best-practices")
    seo = get_score(scores, "seo")

    if performance is not None and performance < 90:

        issues.append(
            create_issue(
                "performance",
                "P1" if performance < 50 else "P2",
                "웹사이트 로딩 속도 개선 필요",
                f"성능 점수 {performance}점",
                "페이지 로딩이 느리면 사용자가 "
                "콘텐츠를 확인하기 전에 이탈할 수 있습니다."
            )
        )

    if accessibility is not None and accessibility < 90:

        issues.append(
            create_issue(
                "accessibility",
                "P1" if accessibility < 50 else "P2",
                "사용자 접근성 개선 필요",
                f"접근성 점수 {accessibility}점",
                "일부 사용자가 콘텐츠를 읽거나 "
                "기능을 이용하는 데 어려움을 겪을 수 있습니다."
            )
        )

    if best_practices is not None and best_practices < 90:

        issues.append(
            create_issue(
                "best_practices",
                "P1" if best_practices < 50 else "P2",
                "웹 개발 권장 기준 개선 필요",
                f"웹 권장사항 점수 {best_practices}점",
                "브라우저 호환성 및 안정성 관련 "
                "개선 항목을 확인할 필요가 있습니다."
            )
        )

    if seo is not None and seo < 90:

        issues.append(
            create_issue(
                "seo",
                "P1" if seo < 50 else "P2",
                "검색엔진 최적화 개선 필요",
                f"SEO 점수 {seo}점",
                "검색엔진이 웹사이트의 콘텐츠를 "
                "이해하기 어려울 수 있습니다."
            )
        )

    if "description" in metadata and not metadata["description"]:

        issues.append(
            create_issue(
                "seo",
                "P2",
                "검색엔진 설명 정보 누락",
                "Meta Description 미설정",
                "검색 결과에 표시할 서비스 소개 정보가 "
                "충분하지 않을 수 있습니다."
            )
        )

    if metadata.get("horizontal_overflow"):

        issues.append(
            create_issue(
                "ux",
                "P1",
                "화면 레이아웃 개선 필요",
                "가로 화면 넘침 감지",
                "일부 콘텐츠가 화면 밖으로 벗어나 "
                "사용자가 이용하기 어려울 수 있습니다."
            )
        )

    missing_alt = metadata.get("missing_alt_count")

    if isinstance(missing_alt, int) and missing_alt > 0:

        issues.append(
            create_issue(
                "accessibility",
                "P2",
                "이미지 대체 설명 개선 필요",
                f"대체 설명 누락 이미지 {missing_alt}개",
                "이미지를 직접 확인하기 어려운 사용자가 "
                "콘텐츠의 의미를 이해하기 어려울 수 있습니다."
            )
        )

    broken_images = metadata.get("broken_image_count")

    if isinstance(broken_images, int) and broken_images > 0:

        issues.append(
            create_issue(
                "ux",
                "P1",
                "표시되지 않는 이미지 발견",
                f"이미지 로딩 오류 {broken_images}개",
                "일부 이미지가 정상적으로 표시되지 않아 "
                "콘텐츠 전달에 문제가 발생할 수 있습니다."
            )
        )

    return issues


# ==========================================
# Vibe Coding Issues
# ==========================================

def extract_vibe_issues(audit: dict):

    vibe = audit.get("vibe") or {}

    issues = []

    seen = set()

    priority_order = {
        "P1": 0,
        "P2": 1,
        "P3": 2
    }

    for category in VIBE_WEIGHTS:

        result = vibe.get(category) or {}

        for issue in result.get("issues") or []:

            key = (
                issue.get("category"),
                issue.get("title"),
                issue.get("evidence")
            )

            if key in seen:
                continue

            seen.add(key)

            issues.append({
                **issue,
                "source": category
            })

    # Broken Images
    browser = audit.get("browser") or {}

    metadata = browser.get("metadata") or {}

    broken_images = metadata.get(
        "broken_image_count"
    )

    if type(broken_images) is int and broken_images > 0:

        issues.append({
            "category": "ux",
            "source": "browser",
            "priority": "P2",
            "title": "이미지 로딩 오류",
            "user_title": "일부 이미지가 표시되지 않아요",
            "evidence": f"로딩 실패 이미지 {broken_images}개",
            "description": (
                "초기 화면에서 정상적으로 표시되지 "
                "않은 이미지가 발견되었습니다."
            ),
            "user_impact": (
                "콘텐츠를 확인하기 어렵거나 "
                "서비스 신뢰도가 낮아질 수 있습니다."
            )
        })

    issues.sort(
        key=lambda issue:
        priority_order.get(
            issue.get("priority"), 3
        )
    )

    return issues


# ==========================================
# Summary
# ==========================================

def generate_summary(
    health_score,
    issues,
    audit_type
):

    target = (
        "웹서비스"
        if audit_type == "vibe"
        else "웹사이트"
    )

    if health_score is None:
        return (
            "일부 진단 데이터를 수집하지 못했습니다. "
            "확인 가능한 진단 결과를 제공합니다."
        )

    if health_score >= 90 and not issues:
        return (
            f"{target}의 측정된 기본 품질이 양호합니다. "
            "이번 진단 범위에서 주요 문제가 발견되지 않았습니다."
        )

    if health_score >= 90:
        return (
            f"{target}의 기본 품질은 양호하지만 "
            "일부 개선이 필요한 항목이 발견되었습니다."
        )

    if health_score >= 50:
        return (
            f"{target}의 일부 영역에서 "
            "개선이 필요한 항목이 발견되었습니다. "
            "주요 개선 사항을 확인해 보세요."
        )

    return (
        f"{target}의 측정된 품질 또는 안정성에 "
        "우선적인 개선이 필요합니다."
    )


# ==========================================
# Free Report
# ==========================================

def generate_report(audit: dict):

    audit_type = audit.get(
        "audit_type", "website"
    )

    scores = audit.get("scores") or {}

    errors = audit.get("errors") or []

    # -------------------------
    # Vibe Coding Report
    # -------------------------

    if audit_type == "vibe":

        score_result = calculate_vibe_score(audit)

        health_score = score_result[
            "health_score"
        ]

        metrics = extract_vibe_metrics(audit)

        issues = extract_vibe_issues(audit)

        summary = generate_vibe_summary(
            score_result,
            issues
        )

        vibe = audit.get("vibe") or {}

        categories = {
            key: {
                "status": value.get("status"),
                "score": value.get("score"),
                "observed_score": value.get(
                    "observed_score",
                    value.get("score")
                )
            }
            for key, value in vibe.items()
        }

        free_report = {
            "audit_type": audit_type,

            "summary": summary,

            "health_score": health_score,

            "observed_health_score":
                score_result["observed_health_score"],

            "coverage":
                score_result["coverage"],

            "measured_categories":
                score_result["measured_categories"],

            "partial_categories":
                score_result["partial_categories"],

            "unmeasured_categories":
                score_result["unmeasured_categories"],

            "scores": scores,

            "pagespeed_scores":
                audit.get("pagespeed_scores") or {},

            "categories": categories,

            "metrics": metrics,

            "issue_count": len(issues),

            "top_issues": issues[:3]
        }

    # -------------------------
    # Website Report
    # -------------------------

    else:

        health_score = calculate_website_score(
            audit
        )

        issues = extract_website_issues(audit)

        priority_order = {
            "P1": 0,
            "P2": 1,
            "P3": 2
        }

        issues.sort(
            key=lambda issue:
            priority_order.get(
                issue.get("priority"), 3
            )
        )

        summary = generate_summary(
            health_score,
            issues,
            audit_type
        )

        free_report = {
            "audit_type": audit_type,

            "summary": summary,

            "health_score": health_score,

            "scores": scores,

            "metrics": {},

            "issue_count": len(issues),

            "top_issues": issues[:3]
        }

    # -------------------------
    # Report Status
    # -------------------------

    status = (
        "partial"
        if (
            errors
            or health_score is None
            or audit.get("status") != "completed"
        )
        else "completed"
    )

    return {
        "report_id": str(uuid4()),

        "audit_id": audit["audit_id"],

        "url": audit["url"],

        "device": audit["device"],

        "audit_type": audit_type,

        "status": status,

        "created_at":
            datetime.now(timezone.utc).isoformat(),

        "free": free_report,

        "premium": None,

        "errors": errors
    }

# ==========================================
# Free Report - Vibe
# ==========================================

def generate_vibe_summary(
    score_result: dict,
    issues: list
):

    coverage = score_result["coverage"]

    health_score = score_result["health_score"]

    observed_score = score_result[
        "observed_health_score"
    ]

    critical_count = sum(
        1 for issue in issues
        if issue.get("priority") == "P1"
    )

    if critical_count > 0:

        return (
            f"우선 확인이 필요한 문제 "
            f"{critical_count}건이 발견되었습니다. "
            f"진단 범위는 {coverage}%이며 "
            "주요 문제부터 개선해 주세요."
        )

    if observed_score is None:

        return (
            "충분한 진단 데이터를 수집하지 못했습니다. "
            "확인 가능한 진단 결과를 제공합니다."
        )

    if coverage < 100:

        if issues:

            return (
                f"측정된 범위에서 개선 및 확인 항목 "
                f"{len(issues)}건이 발견되었습니다. "
                f"진단 범위는 {coverage}%이며 "
                "미측정 기능은 별도 확인이 필요합니다."
            )

        return (
            "측정된 범위에서 주요 문제가 "
            "발견되지 않았습니다. "
            f"진단 범위는 {coverage}%이며 "
            "전체 기능의 정상 작동 여부는 "
            "추가 확인이 필요합니다."
        )

    if health_score >= 90 and not issues:

        return (
            "이번 진단 범위에서 "
            "웹서비스의 기본 품질이 양호합니다."
        )

    if health_score >= 50:

        return (
            "웹서비스의 일부 영역에서 "
            "개선이 필요한 항목이 발견되었습니다."
        )

    return (
        "웹서비스의 안정성 및 품질 개선이 필요합니다. "
        "우선순위가 높은 문제부터 확인해 주세요."
    )