import sys
import json
import asyncio
import argparse

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(BASE_DIR))


from services.audit import run_audit

from services.analyzer import (
    prepare_audit_data,
    prepare_vibe_data,
    analyze_audit,
)

from schemas.report import AIAnalysis


# ========================================
# Measurement Unit Test
# ========================================

def test_measurement():

    audit = {
        "audit_type": "vibe",

        "vibe": {
            "runtime": {
                "status": "measured",
                "score": 100,
            },
            "network": {
                "status": "partial",
                "score": None,
            },
            "functionality": {
                "status": "partial",
                "score": None,
            },
            "responsive": {
                "status": "measured",
                "score": 100,
            },
            "performance": {
                "status": "measured",
                "score": 99,
            },
            "security": {
                "status": "measured",
                "score": 80,
            },
        },
    }

    result = prepare_vibe_data(audit)

    measurement = result["measurement"]

    assert measurement["health_score"] is None

    assert measurement[
        "observed_health_score"
    ] == 96

    assert measurement["coverage"] == 60

    assert len(
        measurement["measured_categories"]
    ) == 4

    assert len(
        measurement["partial_categories"]
    ) == 2

    print("[PASS] Partial measurement")


def test_unmeasured():

    result = prepare_vibe_data({
        "audit_type": "vibe",
        "vibe": {},
    })

    measurement = result["measurement"]

    assert measurement["health_score"] is None

    assert measurement[
        "observed_health_score"
    ] is None

    assert measurement["coverage"] == 0

    assert len(
        measurement["unmeasured_categories"]
    ) == 6

    print("[PASS] Unmeasured categories")


def test_zero_score():

    result = prepare_vibe_data({
        "audit_type": "vibe",

        "vibe": {
            "runtime": {
                "status": "measured",
                "score": 0,
            },
        },
    })

    assert result["measurement"][
        "observed_health_score"
    ] == 0

    assert result["measurement"][
        "coverage"
    ] == 20

    print("[PASS] Zero score")


# ========================================
# Integration Test
# ========================================

async def test_analyzer(
    url: str,
    audit_type: str,
    call_ai: bool = False
):

    print("\n" + "=" * 50)
    print(f"Audit Type: {audit_type}")
    print(f"URL: {url}")
    print("=" * 50)

    audit = await run_audit(
        url,
        mobile=True,
        audit_type=audit_type,
    )

    if audit["status"] == "failed":
        raise RuntimeError(
            "진단 데이터 수집 실패"
        )

    data = prepare_audit_data(audit)

    assert data["audit_type"] == audit_type

    if audit_type == "vibe":

        assert len(data["categories"]) == 6

        assert "measurement" in data

        print(
            "[PASS] Vibe categories"
        )

    else:

        assert "seo" in data
        assert "ux" in data
        assert "categories" not in data

        print(
            "[PASS] Website data"
        )

    print("\n[PREPARED DATA]")

    print(
        json.dumps(
            data,
            ensure_ascii=False,
            indent=2,
        )
    )

    if not call_ai:

        print(
            "\n[SKIP] AI API call"
        )

        return

    print("\n[AI ANALYSIS START]")

    result = await analyze_audit(audit)

    AIAnalysis.model_validate(result)

    print(
        json.dumps(
            result,
            ensure_ascii=False,
            indent=2,
        )
    )

    print("\n[PASS] AI schema validation")


async def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--type",
        choices=["website", "vibe"],
        default="vibe",
    )

    parser.add_argument(
        "--url",
        default="https://zerofound.studio",
    )

    parser.add_argument(
        "--ai",
        action="store_true",
    )

    args = parser.parse_args()

    test_measurement()
    test_unmeasured()
    test_zero_score()

    await test_analyzer(
        args.url,
        args.type,
        args.ai,
    )


if __name__ == "__main__":

    asyncio.run(main())