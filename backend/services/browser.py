"""Browser-based website inspection."""

import time

import asyncio
import traceback

from playwright.async_api import async_playwright
from pathlib import Path
from uuid import uuid4
from urllib.parse import urlsplit, urlunsplit


SCREENSHOT_DIR = (
    Path(__file__).resolve().parents[1]
    / "storage"
    / "screenshots"
)

SCREENSHOT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

API_RESOURCE_TYPES = {"xhr", "fetch"}

SECURITY_HEADERS = {
    "content-security-policy",
    "strict-transport-security",
    "x-content-type-options",
    "x-frame-options",
    "referrer-policy",
    "permissions-policy",
}


def sanitize_url(url: str) -> str:
    """Remove credentials, query strings and fragments."""

    try:
        parsed = urlsplit(url)

        if parsed.scheme not in ("http", "https"):
            return parsed.scheme + ":"

        host = parsed.hostname or ""

        if ":" in host:
            host = f"[{host}]"

        if parsed.port:
            host += f":{parsed.port}"

        return urlunsplit((
            parsed.scheme,
            host,
            parsed.path,
            "",
            ""
        ))

    except ValueError:
        return ""


async def analyze_browser(
    url: str,
    mobile: bool = True
):

    stage = "initialize"

    print(
        f"[BROWSER] Started: {sanitize_url(url)}",
        flush=True,
    )

    console_errors = []
    page_errors = []
    network_errors = []
    failed_requests = []

    api_requests = []
    api_failed_requests = []
    mixed_content = []

    observed_api_requests = {}
    finished_api_requests = set()

    async with async_playwright() as p:

        print("[BROWSER] 02. Chromium 실행 시작", flush=True)

        browser = await p.chromium.launch(
            headless=True
        )

        print("[BROWSER] 03. Chromium 실행 완료", flush=True)

        try:
            options = (
                p.devices["iPhone 13"]
                if mobile
                else {
                    "viewport": {
                        "width": 1440,
                        "height": 900
                    }
                }
            )

            context = await browser.new_context(
                **options
            )

            page = await context.new_page()

            # -------------------------
            # Runtime
            # -------------------------

            def handle_console(message):

                if message.type == "error":
                    console_errors.append(
                        message.text[:2000]
                    )

            def handle_page_error(error):

                page_errors.append(
                    str(error)[:2000]
                )

            # -------------------------
            # Request
            # -------------------------

            def handle_request(request):

                if request.resource_type in API_RESOURCE_TYPES:

                    observed_api_requests[request] = {
                        "url": sanitize_url(request.url),
                        "method": request.method,
                        "resource_type": request.resource_type
                    }

                if (
                    page.url.startswith("https://")
                    and request.url.startswith("http://")
                    and request.resource_type != "document"
                ):
                    mixed_content.append({
                        "url": sanitize_url(request.url),
                        "resource_type": request.resource_type
                    })

            # -------------------------
            # Response
            # -------------------------

            def handle_response(response):

                request = response.request

                if response.status >= 400:

                    network_errors.append({
                        "url": sanitize_url(response.url),
                        "status": response.status,
                        "resource_type": request.resource_type,
                        "method": request.method
                    })

            # -------------------------
            # Completed API Request
            # -------------------------

            async def handle_request_finished(request):

                if request.resource_type not in API_RESOURCE_TYPES:
                    return

                try:
                    response = await request.response()

                    if response is None:
                        return

                    timing = request.timing

                    response_time = timing.get(
                        "responseEnd", -1
                    )

                    api_requests.append({
                        "url": sanitize_url(request.url),
                        "method": request.method,
                        "resource_type": request.resource_type,
                        "status": response.status,
                        "response_time_ms": (
                            round(response_time, 2)
                            if response_time >= 0
                            else None
                        ),
                        "success": (
                            200 <= response.status < 300
                        )
                    })

                    finished_api_requests.add(request)

                except Exception as e:
                    print(f"[BROWSER ERROR] {type(e).__name__}: {e}")
                    traceback.print_exc()
                    return None

            # -------------------------
            # Failed Request
            # -------------------------

            def handle_request_failed(request):

                failure = {
                    "url": sanitize_url(request.url),
                    "error": request.failure,
                    "resource_type": request.resource_type,
                    "method": request.method
                }

                failed_requests.append(failure)

                if request.resource_type in API_RESOURCE_TYPES:

                    api_failed_requests.append(failure)

                    finished_api_requests.add(request)

            # -------------------------
            # Event Registration
            # -------------------------

            page.on("console", handle_console)
            page.on("pageerror", handle_page_error)
            page.on("request", handle_request)
            page.on("response", handle_response)

            page.on(
                "requestfinished",
                handle_request_finished
            )

            page.on(
                "requestfailed",
                handle_request_failed
            )

            # -------------------------
            # Page Navigation
            # -------------------------

            print("[BROWSER] 04. 페이지 로딩 시작", flush=True)

            response = await page.goto(
                url,
                wait_until="domcontentloaded",
                timeout=30000
            )

            print("[BROWSER] 05. 페이지 로딩 완료", flush=True)

            await page.wait_for_timeout(2000)

            # -------------------------
            # Metadata
            # -------------------------

            metadata = await page.evaluate("""
                () => ({
                    title: document.title,

                    description:
                        document.querySelector(
                            'meta[name="description"]'
                        )?.content || null,

                    viewport:
                        document.querySelector(
                            'meta[name="viewport"]'
                        )?.content || null,

                    canonical:
                        document.querySelector(
                            'link[rel="canonical"]'
                        )?.href || null,

                    h1: Array.from(
                        document.querySelectorAll('h1')
                    ).map(el => el.innerText),

                    image_count:
                        document.images.length,

                    missing_alt_count:
                        Array.from(document.images)
                        .filter(img =>
                            !img.hasAttribute('alt')
                        ).length,

                    broken_image_count:
                        Array.from(document.images)
                        .filter(img =>
                            img.complete &&
                            img.naturalWidth === 0
                        ).length,

                    horizontal_overflow:
                        document.documentElement.scrollWidth
                        > window.innerWidth
                })
            """)

            # -------------------------
            # Functionality
            # -------------------------

            functionality = await page.evaluate("""
                () => {
                    const links = Array.from(
                        document.querySelectorAll('a[href]')
                    );

                    const buttons = Array.from(
                        document.querySelectorAll(
                            'button, [role="button"], input[type="submit"]'
                        )
                    );

                    const inputs = Array.from(
                        document.querySelectorAll(
                            'input:not([type="hidden"]), textarea, select'
                        )
                    );

                    return {
                        link_count: links.length,

                        internal_link_count:
                            links.filter(el => {
                                try {
                                    const u = new URL(
                                        el.href,
                                        location.href
                                    );

                                    return (
                                        ['http:', 'https:'].includes(
                                            u.protocol
                                        ) &&
                                        u.origin === location.origin
                                    );
                                } catch {
                                    return false;
                                }
                            }).length,

                        external_link_count:
                            links.filter(el => {
                                try {
                                    const u = new URL(
                                        el.href,
                                        location.href
                                    );

                                    return (
                                        ['http:', 'https:'].includes(
                                            u.protocol
                                        ) &&
                                        u.origin !== location.origin
                                    );
                                } catch {
                                    return false;
                                }
                            }).length,

                        placeholder_link_count:
                            links.filter(el => {
                                const href =
                                    el.getAttribute('href')?.trim();

                                return !href || href === '#';
                            }).length,

                        button_count: buttons.length,

                        disabled_button_count:
                            buttons.filter(el =>
                                el.disabled ||
                                el.getAttribute('aria-disabled') === 'true'
                            ).length,

                        input_count: inputs.length,

                        form_count:
                            document.forms.length,

                        interaction_tested: false,

                        link_destinations_tested: false
                    };
                }
            """)

            # -------------------------
            # Responsive
            # -------------------------

            responsive = await page.evaluate("""
                () => {
                    const width = window.innerWidth;

                    const elements = Array.from(
                        document.querySelectorAll('body *')
                    );

                    const overflow = elements
                        .filter(el => {
                            const rect =
                                el.getBoundingClientRect();

                            const style =
                                window.getComputedStyle(el);

                            return (
                                rect.width > 0 &&
                                rect.height > 0 &&
                                style.display !== 'none' &&
                                style.visibility !== 'hidden' &&
                                rect.right > width + 1
                            );
                        });

                    return {
                        viewport_width: width,

                        viewport_height:
                            window.innerHeight,

                        document_width:
                            document.documentElement.scrollWidth,

                        horizontal_overflow:
                            document.documentElement.scrollWidth
                            > width,

                        overflow_element_count:
                            overflow.length,

                        overflow_elements:
                            overflow.slice(0, 20).map(el => {
                                const rect =
                                    el.getBoundingClientRect();

                                return {
                                    tag: el.tagName.toLowerCase(),
                                    width: Math.round(rect.width),
                                    right: Math.round(rect.right)
                                };
                            })
                    };
                }
            """)

            # -------------------------
            # Security
            # -------------------------

            headers = (
                await response.all_headers()
                if response
                else {}
            )

            security_headers = {
                key: key in headers
                for key in SECURITY_HEADERS
            }


            # -------------------------
            # Screenshot
            # -------------------------

            start = time.perf_counter()

            print("[BROWSER] 06. Screenshot 생성 시작", flush=True)

            device = (
                "mobile" if mobile else "desktop"
            )

            filename = (
                f"{uuid4().hex}_{device}.png"
            )

            screenshot_path = (
                SCREENSHOT_DIR / filename
            )

            await page.screenshot(
                path=str(screenshot_path),
                full_page=False,
                animations="disabled"
            )

            print(f"[BROWSER] Screenshot: {time.perf_counter() - start:.2f}s")
            
            # -------------------------
            # API Metrics
            # -------------------------

            api_http_errors = [
                item for item in api_requests
                if item["status"] >= 400
            ]

            api_success_count = sum(
                1 for item in api_requests
                if item["success"]
            )

            pending_api_requests = [
                item
                for request, item
                in observed_api_requests.items()
                if request not in finished_api_requests
            ]

            response_times = [
                item["response_time_ms"]
                for item in api_requests
                if item["response_time_ms"] is not None
            ]

            api = {
                "observed": bool(observed_api_requests),

                "request_count": len(
                    observed_api_requests
                ),

                "completed_count": len(api_requests),

                "success_count": api_success_count,

                "http_error_count": len(
                    api_http_errors
                ),

                "failed_count": len(
                    api_failed_requests
                ),

                "pending_count": len(
                    pending_api_requests
                ),

                "error_count": (
                    len(api_http_errors)
                    + len(api_failed_requests)
                    if observed_api_requests
                    else None
                ),

                "average_response_time_ms": (
                    round(
                        sum(response_times)
                        / len(response_times),
                        2
                    )
                    if response_times
                    else None
                ),

                "requests": api_requests[:100],

                "http_errors": api_http_errors[:50],

                "failed_requests":
                    api_failed_requests[:50],

                "pending_requests":
                    pending_api_requests[:50]
            }

            security = {
                "https": page.url.startswith(
                    "https://"
                ),

                "headers_observed": response is not None,

                "headers": security_headers,

                "mixed_content_count": len(
                    mixed_content
                ),

                "mixed_content": mixed_content[:50]
            }

            # -------------------------
            # Result
            # -------------------------

            return {
                "url": url,
                "final_url": page.url,
                "device": device,

                "status_code": (
                    response.status
                    if response
                    else None
                ),

                # Existing Data
                "metadata": metadata,
                "console_errors": console_errors,
                "page_errors": page_errors,
                "network_errors": network_errors,
                "failed_requests": failed_requests,

                # Vibe Inspection Data
                "api": api,
                "functionality": functionality,
                "responsive": responsive,
                "security": security,

                # Inspection Scope
                "inspection": {
                    "scope": "initial_page",
                    "interaction_tested": False,
                    "authenticated": False,
                    "post_load_wait_ms": 2000
                },

                "screenshot": {
                    "filename": filename,
                    "device": device
                }
            }

        finally:
            await browser.close()