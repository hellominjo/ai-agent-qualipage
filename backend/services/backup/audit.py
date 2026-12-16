
import asyncio

from datetime import datetime, timezone
from uuid import uuid4


# Website Anlyaze
from services.pagespeed import analyze_pagespeed
from services.browser import analyze_browser
from services.website.seo import analyze_seo
from services.website.ux import analyze_ux


async def run_audit(
    url: str,
    mobile: bool = True,
    audit_type: str = "website"
):

    strategy = "mobile" if mobile else "desktop"

    print("[AUDIT] URL:", url)
    print("[AUDIT] Device:", strategy)


    results = await asyncio.gather(
        analyze_pagespeed(
            url,
            strategy=strategy
        ),
        analyze_browser(
            url,
            mobile=mobile
        ),
        return_exceptions=True
    )

    pagespeed, browser = results

    errors = []

    if isinstance(pagespeed, Exception):
        print("[ERROR] PageSpeed:", repr(pagespeed))
        errors.append("pagespeed")
        pagespeed = None

    if isinstance(browser, Exception):
        if "ERR_NAME_NOT_RESOLVED" in str(browser):
            errors.append("domain_not_found")
        else:
            errors.append("browser")

        browser = None

    seo = None
    ux = None

    if browser is not None:
        seo = analyze_seo(
            browser.get("metadata", {})
        )

        ux = analyze_ux(browser)

    if len(errors) == 2:
        status = "failed"
    elif errors:
        status = "partial"
    else:
        status = "completed"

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
