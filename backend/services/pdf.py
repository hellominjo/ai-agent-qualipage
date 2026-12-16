"""QualiPage PDF report generation."""

import os
import base64
import re

from pathlib import Path
from datetime import datetime

from jinja2 import Environment, FileSystemLoader, select_autoescape
from playwright.async_api import async_playwright
from pypdf import PdfReader

from utils.filename import generate_file_key

BASE_DIR = Path(__file__).resolve().parents[1]

TEMPLATE_DIR = BASE_DIR / "templates" / "report"
REPORT_DIR = BASE_DIR / "storage" / "reports"
ANNOTATION_DIR = BASE_DIR / "storage" / "annotations"
SCREENSHOT_DIR = BASE_DIR / "storage" / "screenshots"

MAX_PAGES = 15

WEBSITE_CATEGORIES = [
    ("performance", "사이트 속도",
     "페이지가 얼마나 빠르고 안정적으로 표시되는지 평가합니다."),
    ("seo", "검색 최적화",
     "검색엔진이 웹사이트의 콘텐츠를 수집하고 인식할 수 있는지 평가합니다."),
    ("accessibility", "사용자 접근성",
     "다양한 사용자가 웹사이트의 콘텐츠와 기능을 이용할 수 있는지 평가합니다."),
    ("best-practices", "웹 표준 준수",
     "안전한 연결과 웹 개발 권장 기준의 준수 여부를 평가합니다."),
]

VIBE_CATEGORIES = [
    ("runtime", "서비스 안정성",
     "서비스 실행 상태와 오류 발생 여부를 평가합니다."),
    ("network", "API 및 네트워크",
     "API 요청 및 응답 상태와 네트워크 오류를 평가합니다."),
    ("functionality", "기능 정상 작동",
     "서비스 이용에 필요한 기능의 구성 상태를 확인합니다."),
    ("responsive", "반응형 화면",
     "접속 환경에 따른 화면 배치 상태를 평가합니다."),
    ("performance", "웹사이트 성능",
     "페이지가 얼마나 빠르고 안정적으로 표시되는지 평가합니다."),
    ("security", "기본 보안 설정",
     "HTTPS 연결과 외부에서 확인 가능한 보안 설정을 평가합니다."),
]

PRIORITY_LABELS = {
    "P1": "긴급",
    "P2": "우선",
    "P3": "보통",
}

METRIC_LABELS = {
    "fcp": "첫 콘텐츠 표시 시간",
    "lcp": "주요 콘텐츠 표시 시간",
    "cls": "화면 배치 변화량",
    "tbt": "메인 스레드 차단 시간",
    "si": "화면 표시 속도",
    "speed_index": "화면 표시 속도",
    "tti": "상호작용 가능 시간",
    "ttfb": "서버 초기 응답 시간",
    "page_errors": "페이지 실행 오류",
    "console_errors": "콘솔 오류",
    "api_errors": "API 오류",
    "api_observed": "API 요청 관찰 여부",
    "api_request_count": "API 요청 수",
    "api_success_count": "API 요청 성공 수",
    "api_pending_count": "응답 대기 요청 수",
    "average_response_time_ms": "평균 API 응답 시간",
    "network_errors": "네트워크 오류",
    "failed_requests": "리소스 요청 실패",
    "broken_images": "깨진 이미지",
    "horizontal_overflow": "가로 화면 넘침",
    "link_count": "링크 요소",
    "placeholder_link_count": "임시 링크",
    "button_count": "버튼 요소",
    "input_count": "입력 요소",
    "interaction_tested": "실제 기능 실행",
    "viewport_width": "화면 너비",
    "document_width": "문서 너비",
    "overflow_element_count": "화면 밖 요소",
    "https": "HTTPS 연결",
    "missing_security_headers": "누락된 보안 헤더",
    "mixed_content_count": "혼합 콘텐츠",
    "missing_alt_count": "이미지 대체 텍스트 누락",
}


def score_color(score):

    if score is None:
        return "#64748b"

    if score >= 90:
        return "#16a34a"

    if score >= 50:
        return "#d97706"

    return "#dc2626"


def normalize_score(value):

    if isinstance(value, bool):
        return None

    if isinstance(value, (int, float)):
        if 0 <= value <= 100:
            return round(value)

    return None


def get_score(scores, key):

    value = scores.get(key)

    if value is None:
        value = scores.get(key.replace("-", "_"))

    return normalize_score(value)


def format_value(key, value):

    if value is None:
        return "미측정"

    if key == "interaction_tested":
        return "PASS" if value else "미검증"

    if key == "api_observed":
        return "관찰됨" if value else "없음"

    if key == "horizontal_overflow":
        return "개선 필요" if value else "없음"

    if isinstance(value, bool):
        return "PASS" if value else "개선 필요"

    if isinstance(value, (int, float)):

        if key.endswith("_ms"):
            return f"{value:g}ms"

        if key in {
            "page_errors",
            "console_errors",
            "network_errors",
            "api_errors",
            "failed_requests",
            "broken_images",
            "mixed_content_count",
            "missing_alt_count",
            "overflow_element_count",
        }:
            return "없음" if value == 0 else f"{value:g}개"

        return f"{value:g}"

    if isinstance(value, list):
        return ", ".join(map(str, value)) if value else "없음"

    if isinstance(value, dict):
        return value.get("display_value") or value.get(
            "displayValue"
        ) or "미측정"

    return str(value)


def load_vision_image(vision):

    if not vision:
        return None

    annotation = vision.get("annotation") or {}

    candidates = [
        (
            ANNOTATION_DIR,
            annotation.get("annotated_filename")
        ),
        (
            SCREENSHOT_DIR,
            annotation.get("source_filename")
        ),
    ]

    for directory, filename in candidates:

        if not isinstance(filename, str):
            continue

        path = (directory / filename).resolve()

        if not path.is_relative_to(directory.resolve()):
            continue

        if not path.is_file():
            continue

        if path.suffix.lower() != ".png":
            continue

        if path.stat().st_size > 10 * 1024 * 1024:
            continue

        encoded = base64.b64encode(
            path.read_bytes()
        ).decode("utf-8")

        return f"data:image/png;base64,{encoded}"

    return None


def normalize_issues(issues):

    result = []

    for issue in issues or []:

        if not isinstance(issue, dict):
            continue

        item = dict(issue)

        priority = item.get("priority", "P3")

        if priority not in PRIORITY_LABELS:
            priority = "P3"

        item["priority"] = priority
        item["priority_label"] = PRIORITY_LABELS[priority]

        result.append(item)

    return sorted(
        result,
        key=lambda item: {
            "P1": 0,
            "P2": 1,
            "P3": 2,
        }.get(item["priority"], 3)
    )


def prepare_categories(premium, audit_type):

    definitions = (
        WEBSITE_CATEGORIES
        if audit_type == "website"
        else VIBE_CATEGORIES
    )

    scores = premium.get("scores") or {}
    measurements = premium.get("categories") or {}

    categories = []

    for key, label, description in definitions:

        score = get_score(scores, key)

        measurement = measurements.get(key) or {}

        status = measurement.get("status")

        if status is None:
            status = (
                "measured"
                if score is not None
                else "unmeasured"
            )

        categories.append({
            "key": key,
            "name": label,
            "description": description,
            "score": score,
            "color": score_color(score),
            "status": status,
            "status_label": (
                "확인 필요"
                if status == "partial"
                else "미측정"
            ),
        })

    return categories


def prepare_report_data(data):

    # Premium 전체 결과 또는 DB premium_report 지원
    premium = (
        data.get("premium")
        or data.get("premium_report")
        or data
    )

    if not isinstance(premium, dict):
        raise ValueError("Premium 데이터가 없습니다.")

    audit_type = premium.get(
        "audit_type",
        data.get("audit_type", "website")
    )

    if audit_type not in ("website", "vibe"):
        raise ValueError("지원하지 않는 진단 유형입니다.")

    if not premium.get("summary"):
        raise ValueError("AI 종합 분석 데이터가 없습니다.")

    categories = prepare_categories(
        premium,
        audit_type
    )

    health_score = normalize_score(
        premium.get("health_score")
    )

    is_partial = health_score is None

    if is_partial:
        health_score = normalize_score(
            premium.get("observed_health_score")
        )

    vision = premium.get("vision") or {}

    issues = normalize_issues(
        premium.get("issues", [])
    )

    vision_issues = vision.get("issues") or []

    metrics = premium.get("metrics") or {}

    metric_rows = [
        {
            "name": METRIC_LABELS[key],
            "value": format_value(key, value),
        }
        for key, value in metrics.items()
        if key in METRIC_LABELS
    ]

    report_id = (
        data.get("report_id")
        or data.get("id")
        or premium.get("report_id")
        or "sample"
    )

    generated_at = (
        data.get("generated_at")
        or data.get("premium_generated_at")
        or ""
    )

    try:
        report_date = datetime.fromisoformat(
            generated_at.replace("Z", "+00:00")
        ).strftime("%Y.%m.%d")
    except (ValueError, TypeError, AttributeError):
        report_date = "미확인"

    return {
        "report_id": str(report_id),
        "audit_id": data.get("audit_id"),
        "generated_at": generated_at,
        "url": data.get("url") or premium.get("url") or "미확인",
        "device": data.get("device") or premium.get("device") or "미확인",
        "date": report_date,
        "audit_type": audit_type,
        "audit_type_label": (
            "웹사이트"
            if audit_type == "website"
            else "바이브코딩 사이트"
        ),
        "health_score": health_score,
        "health_color": score_color(health_score),
        "is_partial": is_partial,
        "categories": categories,
        "summary": premium["summary"],
        "strengths": premium.get("strengths") or [],
        "issues": issues,
        "quick_wins": premium.get("quick_wins") or [],
        "roadmap": premium.get("improvement_roadmap") or [],
        "master_prompt": premium.get("master_prompt") or {},
        "limitations": premium.get("limitations") or [],
        "vision": vision,
        "vision_issues": vision_issues,
        "vision_image": load_vision_image(vision),
        "metrics": metric_rows,
        "priority_counts": {
            p: sum(
                issue["priority"] == p
                for issue in issues
            )
            for p in PRIORITY_LABELS
        },
    }


async def generate_pdf(data: dict):

    report = prepare_report_data(data)

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    safe_id = re.sub(
        r"[^a-zA-Z0-9_-]",
        "_",
        report["report_id"]
    )[:100]

    file_key = generate_file_key(
    report["url"],
    report["report_id"],
    report["generated_at"]
    )

    filename = f"QualiPage_{file_key}.pdf"

    output_path = REPORT_DIR / filename

    env = Environment(
        loader=FileSystemLoader(str(TEMPLATE_DIR)),
        autoescape=select_autoescape(["html", "xml"]),
    )

    template = env.get_template("report.html")

    css = (
        TEMPLATE_DIR / "report.css"
    ).read_text(encoding="utf-8")

    html = template.render(
        report=report,
        css=css
    )

    # HTML Preview
    if os.getenv("REPORT_HTML_PREVIEW", "false").lower() == "true":
        preview_dir = (
            Path(__file__).resolve().parents[1]
            / "storage"
            / "html"
        )

        preview_dir.mkdir(parents=True, exist_ok=True)

        preview_path = preview_dir / "report_preview.html"
        preview_path.write_text(html, encoding="utf-8")

        print(f"[PDF] HTML Preview: {preview_path}")

    async with async_playwright() as playwright:

        browser = await playwright.chromium.launch(
            headless=True
        )

        try:

            page = await browser.new_page(
                viewport={
                    "width": 794,
                    "height": 1123
                }
            )

            # PDF 생성 중 외부 리소스 호출 방지
            await page.route(
                "**/*",
                lambda route: route.abort()
            )

            await page.set_content(
                html,
                wait_until="load"
            )

            await page.evaluate(
                "document.fonts.ready"
            )

            pdf_bytes = await page.pdf(
                format="A4",
                print_background=True,
                prefer_css_page_size=True,
                display_header_footer=True,
                header_template="<div></div>",
                footer_template="""
                <div style="
                    width:100%;
                    padding:0 16mm;
                    font-size:9px;
                    color:#94a3b8;
                    display:flex;
                    justify-content:space-between;
                ">
                    <span>QualiPage · Zerofound Studio</span>
                    <span>
                        <span class="pageNumber"></span>
                        /
                        <span class="totalPages"></span>
                    </span>
                </div>
                """,
                margin={
                    "top": "14mm",
                    "bottom": "16mm",
                    "left": "15mm",
                    "right": "15mm",
                }
            )

        finally:
            await browser.close()

    from io import BytesIO

    page_count = len(
        PdfReader(BytesIO(pdf_bytes)).pages
    )

    if page_count > MAX_PAGES:
        raise ValueError(
            f"PDF 최대 페이지 초과: {page_count}/{MAX_PAGES}"
        )

    output_path.write_bytes(pdf_bytes)

    print("[PDF] Generated:", filename)
    print("[PDF] Pages:", page_count)

    return {
        "filename": filename,
        "path": str(output_path),
        "page_count": page_count,
        "size_bytes": output_path.stat().st_size,
        "status": "completed",
    }