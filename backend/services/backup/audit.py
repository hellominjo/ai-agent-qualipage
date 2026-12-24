import asyncio
import logging
import time

from datetime import datetime, timezone
from uuid import uuid4

# Website Analyze
from services.pagespeed import analyze_pagespeed
from services.browser import analyze_browser
from services.website.seo import analyze_seo
from services.website.ux import analyze_ux

logger = logging.getLogger(__name__)


# ========================================
# 공통 분석 실행 함수
# ========================================

async def run_analysis(
    name,
    coroutine,
    timeout=60
):

    started_at = time.perf_counter()

    try:
        logger.info("[%s] 분석 시작", name.upper())

        result = await asyncio.wait_for(
            coroutine,
            timeout=timeout
        )

        if result is None:
            raise ValueError("분석 결과가 None입니다.")

        if not isinstance(result, dict):
            raise TypeError("분석 결과가 dict 형식이 아닙니다.")

        elapsed = time.perf_counter() - started_at

        logger.info(
            "[%s] 분석 완료: %.2fs",
            name.upper(),
            elapsed
        )

        return {
            "name": name,
            "success": True,
            "data": result,
            "error": None,
            "elapsed": round(elapsed, 2)
        }

    except asyncio.TimeoutError:

        elapsed = time.perf_counter() - started_at

        logger.warning(
            "[%s] Timeout: %.2fs",
            name.upper(),
            elapsed
        )

        return {
            "name": name,
            "success": False,
            "data": None,
            "error": f"Timeout ({timeout}s)",
            "elapsed": round(elapsed, 2)
        }

    except Exception as e:

        elapsed = time.perf_counter() - started_at

        logger.exception(
            "[%s] 분석 실패: %s",
            name.upper(),
            str(e)
        )

        return {
            "name": name,
            "success": False,
            "data": None,
            "error": f"{type(e).__name__}: {e}",
            "elapsed": round(elapsed, 2)
        }


# ========================================
# 웹사이트 통합 진단
# ========================================

async def run_audit(
    url: str,
    mobile: bool = True,
    audit_type: str = "website"
):

    started_at = time.perf_counter()

    strategy = "mobile" if mobile else "desktop"

    logger.info("[AUDIT] URL: %s", url)
    logger.info("[AUDIT] Device: %s", strategy)
    logger.info("[AUDIT] Type: %s", audit_type)


    # ====================================
    # STEP 1. PageSpeed / Browser 병렬 분석
    # ====================================

    results = await asyncio.gather(
        run_analysis(
            "pagespeed",
            analyze_pagespeed(
                url,
                strategy=strategy
            ),
            timeout=60
        ),
        run_analysis(
            "browser",
            analyze_browser(
                url,
                mobile=mobile
            ),
            timeout=45
        )
    )


    # ====================================
    # STEP 2. 분석 결과 분리
    # ====================================

    analysis_results = {
        result["name"]: result
        for result in results
    }

    pagespeed_result = analysis_results["pagespeed"]
    browser_result = analysis_results["browser"]

    pagespeed = pagespeed_result["data"]
    browser = browser_result["data"]


    # ====================================
    # STEP 3. 오류 및 실행 시간 수집
    # ====================================

    errors = []
    analysis_errors = {}

    if not pagespeed_result["success"]:

        errors.append("pagespeed")

        analysis_errors["pagespeed"] = (
            pagespeed_result["error"]
        )

    if not browser_result["success"]:

        browser_error = browser_result["error"] or ""

        if "ERR_NAME_NOT_RESOLVED" in browser_error:
            errors.append("domain_not_found")
        else:
            errors.append("browser")

        analysis_errors["browser"] = browser_error

    analysis_times = {
        result["name"]: result["elapsed"]
        for result in results
    }


    # ====================================
    # STEP 4. SEO / UX 분석
    # ====================================

    seo = None
    ux = None

    if browser is not None:

        seo_started_at = time.perf_counter()

        try:
            seo = analyze_seo(
                browser.get("metadata") or {}
            )

        except Exception as e:

            logger.exception("[SEO] 분석 실패")

            errors.append("seo")
            analysis_errors["seo"] = str(e)

        finally:
            analysis_times["seo"] = round(
                time.perf_counter() - seo_started_at,
                2
            )


        ux_started_at = time.perf_counter()

        try:
            ux = analyze_ux(browser)

        except Exception as e:

            logger.exception("[UX] 분석 실패")

            errors.append("ux")
            analysis_errors["ux"] = str(e)

        finally:
            analysis_times["ux"] = round(
                time.perf_counter() - ux_started_at,
                2
            )

    else:

        logger.warning(
            "[AUDIT] Browser 분석 실패로 "
            "SEO / UX 분석을 생략합니다."
        )


    # ====================================
    # STEP 5. 최종 분석 상태 결정
    # ====================================

    if pagespeed is None and browser is None:
        status = "failed"

    elif errors:
        status = "partial"

    else:
        status = "completed"


    # ====================================
    # STEP 6. 실행 시간 및 로그
    # ====================================

    total_elapsed = round(
        time.perf_counter() - started_at,
        2
    )

    logger.info("[AUDIT] Status: %s", status)
    logger.info("[AUDIT] Failed: %s", errors)
    logger.info("[AUDIT] Errors: %s", analysis_errors)
    logger.info("[AUDIT] Times: %s", analysis_times)
    logger.info("[AUDIT] Total: %.2fs", total_elapsed)


    # ====================================
    # STEP 7. 최종 결과 반환
    # ====================================

    return {
        "audit_id": str(uuid4()),
        "url": url,
        "audit_type": audit_type,
        "device": strategy,
        "status": status,

        "created_at": datetime.now(
            timezone.utc
        ).isoformat(),

        "scores": (
            pagespeed.get("scores", {})
            if pagespeed else {}
        ),

        "pagespeed": pagespeed,
        "browser": browser,
        "seo": seo,
        "ux": ux,
        "errors": errors
    }