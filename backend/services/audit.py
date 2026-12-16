"""Integrated website and vibe coding audit engine."""

import asyncio

from uuid import uuid4
from datetime import datetime, timezone

from services.pagespeed import analyze_pagespeed
from services.browser import analyze_browser

from services.website.seo import analyze_seo
from services.website.ux import analyze_ux

from services.vibe.runtime import analyze_runtime
from services.vibe.network import analyze_network
from services.vibe.functionality import analyze_functionality
from services.vibe.responsive import analyze_responsive
from services.vibe.security import analyze_security


def get_score(scores: dict, key: str):

    value = scores.get(key)

    if value is None:
        value = scores.get(key.replace("-", "_"))

    if type(value) not in (int, float):
        return None

    if not 0 <= value <= 100:
        return None

    return round(value)


def analyze_performance(pagespeed: dict) -> dict:

    scores = pagespeed.get("scores") or {}

    score = get_score(scores, "performance")

    issues = []

    if score is not None and score < 90:

        issues.append({
            "category": "performance",
            "priority": "P1" if score < 50 else "P2",
            "title": "웹사이트 성능 개선",
            "user_title": "페이지 로딩 속도를 개선해 주세요",
            "evidence": f"사이트 성능 {score}점",
            "description": (
                "페이지 로딩 및 실행 성능에 "
                "개선이 필요한 항목이 있습니다."
            ),
            "user_impact": (
                "사용자가 화면을 확인하기까지 "
                "오래 기다릴 수 있습니다."
            )
        })

    return {
        "category": "performance",
        "status": (
            "measured"
            if score is not None
            else "unmeasured"
        ),
        "score": score,
        "observed_score": score,
        "metrics": {
            "performance_score": score
        },
        "issues": issues
    }


def analyze_vibe(
    browser: dict,
    pagespeed: dict
) -> dict:

    return {
        "runtime": analyze_runtime(browser),

        "network": analyze_network(browser),

        "functionality":
            analyze_functionality(browser),

        "responsive":
            analyze_responsive(browser),

        "performance":
            analyze_performance(pagespeed),

        "security":
            analyze_security(browser)
    }


async def run_audit(
    url: str,
    mobile: bool = True,
    audit_type: str = "website"
):

    if audit_type not in ("website", "vibe"):
        raise ValueError("Invalid audit type")

    device = "mobile" if mobile else "desktop"

    errors = []

    # -------------------------
    # Common Data Collection
    # -------------------------

    pagespeed, browser = await asyncio.gather(
        analyze_pagespeed(
            url,
            strategy=device
        ),
        analyze_browser(
            url,
            mobile=mobile
        ),
        return_exceptions=True
    )

    if isinstance(pagespeed, Exception):

        errors.append("pagespeed")
        pagespeed = None

    if isinstance(browser, Exception):

        print(
            f"[AUDIT] Browser error: "
            f"{type(browser).__name__}: {browser}",
            flush=True,
        )

        errors.append("browser")
        browser = None

    pagespeed_scores = (
        pagespeed.get("scores") or {}
        if pagespeed
        else {}
    )

    # -------------------------
    # Audit Type
    # -------------------------

    seo = None
    ux = None
    vibe = None

    if audit_type == "website":

        if browser:

            seo = analyze_seo(
                browser.get("metadata") or {}
            )

            ux = analyze_ux(browser)

        scores = pagespeed_scores.copy()

    else:

        vibe = analyze_vibe(
            browser or {},
            pagespeed or {}
        )

        scores = {
            key: result.get("score")
            for key, result in vibe.items()
        }

    # -------------------------
    # Collection Status
    # -------------------------

    if pagespeed is None and browser is None:
        status = "failed"

    elif errors:
        status = "partial"

    else:
        status = "completed"

    # -------------------------
    # Result
    # -------------------------

    return {
        "audit_id": str(uuid4()),
        "url": url,
        "device": device,
        "audit_type": audit_type,
        "status": status,
        "created_at":
            datetime.now(timezone.utc).isoformat(),

        # Type-specific Scores
        "scores": scores,

        # Original PageSpeed Scores
        "pagespeed_scores": pagespeed_scores,

        # Common Data
        "pagespeed": pagespeed,
        "browser": browser,

        # Website
        "seo": seo,
        "ux": ux,

        # Vibe
        "vibe": vibe,
        "errors": errors
    }