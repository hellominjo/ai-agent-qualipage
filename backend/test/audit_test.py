"""Integrated audit engine test."""

import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(BASE_DIR))

import asyncio
import json

from services.audit import run_audit
from services.report import generate_report


WEBSITE_URL = "https://zerofound.studio"

VIBE_URL = "https://ai-careerhunter.vercel.app/"


async def test_audit(
    url: str,
    audit_type: str,
    mobile: bool
):

    print("\n" + "=" * 60)

    print(
        f"Audit Type: {audit_type} / "
        f"Device: {'mobile' if mobile else 'desktop'}"
    )

    print("=" * 60)

    audit = await run_audit(
        url=url,
        mobile=mobile,
        audit_type=audit_type
    )

    assert audit["status"] != "failed"

    assert audit["audit_type"] == audit_type

    report = generate_report(audit)

    free = report["free"]

    assert report["premium"] is None

    assert free["audit_type"] == audit_type

    if audit_type == "website":

        assert audit["vibe"] is None

        if audit["pagespeed"] is not None:

            assert set(audit["scores"]) == {
                "performance",
                "accessibility",
                "best-practices",
                "seo"
            }

    else:

        assert audit["vibe"] is not None

        assert set(audit["scores"]) == {
            "runtime",
            "network",
            "functionality",
            "responsive",
            "performance",
            "security"
        }

        assert 0 <= free["coverage"] <= 100

        if free["coverage"] < 100:

            assert free["health_score"] is None

        assert "pagespeed_scores" in free

    assert len(free["top_issues"]) == min(
        free["issue_count"], 3
    )

    print(json.dumps(
        free,
        ensure_ascii=False,
        indent=2
    ))

    print("\nTest Passed")


async def main():

    # TC-01. Website Mobile
    await test_audit(
        WEBSITE_URL,
        "website",
        True
    )

    # TC-02. Website Desktop

    await test_audit(
        WEBSITE_URL,
        "website",
        False
    )

    # TC-03. Vibe Mobile

    await test_audit(
        VIBE_URL,
        "vibe",
        True
    )

    # TC-04. Vibe Desktop

    await test_audit(
        VIBE_URL,
        "vibe",
        False
    )

    print("\nAll audit tests passed.")


if __name__ == "__main__":
    asyncio.run(main())