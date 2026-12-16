"""Free report scoring test."""

import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(BASE_DIR))

import json

from services.report import calculate_vibe_score


def create_audit(
    runtime=100,
    network=100,
    functionality=100,
    responsive=100,
    performance=100,
    security=100
):

    scores = {
        "runtime": runtime,
        "network": network,
        "functionality": functionality,
        "responsive": responsive,
        "performance": performance,
        "security": security
    }

    return {
        "audit_type": "vibe",
        "vibe": {
            key: {
                "status": (
                    "measured"
                    if value is not None
                    else "partial"
                ),
                "score": value,
                "issues": []
            }
            for key, value in scores.items()
        }
    }


def test_case(
    title,
    audit,
    expected_health,
    expected_observed,
    expected_coverage
):

    result = calculate_vibe_score(audit)

    print("\n" + "=" * 60)

    print(title)

    print(json.dumps(
        result,
        ensure_ascii=False,
        indent=2
    ))

    assert (
        result["health_score"]
        == expected_health
    )

    assert (
        result["observed_health_score"]
        == expected_observed
    )

    assert (
        result["coverage"]
        == expected_coverage
    )

    print("Test Passed")


def main():

    # TC-01. All Measured

    test_case(
        "TC-01. All Measured",
        create_audit(),
        100,
        100,
        100
    )

    # TC-02. Partial Measurement

    test_case(
        "TC-02. Partial Measurement",
        create_audit(
            network=None,
            functionality=None,
            performance=99,
            security=80
        ),
        None,
        96,
        60
    )

    # TC-03. All Unmeasured

    test_case(
        "TC-03. All Unmeasured",
        create_audit(
            runtime=None,
            network=None,
            functionality=None,
            responsive=None,
            performance=None,
            security=None
        ),
        None,
        None,
        0
    )

    # TC-04. Weighted Score

    test_case(
        "TC-04. Weighted Score",
        create_audit(
            runtime=80,
            network=60,
            functionality=70,
            responsive=90,
            performance=90,
            security=80
        ),
        77,
        77,
        100
    )

    # TC-05. Performance Only

    test_case(
        "TC-05. Performance Only",
        create_audit(
            runtime=None,
            network=None,
            functionality=None,
            responsive=None,
            performance=99,
            security=None
        ),
        None,
        99,
        15
    )

    # TC-06. Zero Score

    test_case(
        "TC-06. Zero Score",
        create_audit(
            runtime=0,
            network=0,
            functionality=0,
            responsive=0,
            performance=0,
            security=0
        ),
        0,
        0,
        100
    )

    print("\nAll report tests passed.")


if __name__ == "__main__":
    main()