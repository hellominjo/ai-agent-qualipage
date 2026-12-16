import sys
import asyncio
import argparse
import json

from pathlib import Path
from unittest.mock import patch, AsyncMock
from types import SimpleNamespace

BASE_DIR = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(BASE_DIR))

from services.master import (
    prepare_master_data,
    generate_master_prompt
)

from schemas.report import MasterPrompt


def test_prepare_data():

    premium = {
        "audit_type": "vibe",
        "summary": "테스트 분석",
        "scores": {
            "runtime": 100,
            "network": None
        },
        "issues": [],
        "vision": {
            "issues": []
        },
        "coverage": 60,
        "partial_categories": [
            "network",
            "functionality"
        ],
        "limitations": [
            "실제 기능 미검증"
        ]
    }

    data = prepare_master_data(premium)

    assert data["audit_type"] == "vibe"

    assert data["scores"]["network"] is None

    assert data["measurement"]["coverage"] == 60

    assert "network" in (
        data["measurement"]["partial_categories"]
    )

    print("[PASS] Master data preparation")


async def test_mock_generation():

    premium = {
        "audit_type": "website",
        "summary": "테스트 분석",
        "issues": [],
        "vision": {
            "issues": []
        }
    }

    mock_data = {
        "title": "통합 개선 프롬프트",
        "prompt": (
            "현재 웹사이트의 소스코드를 확인하고 "
            "다음 사항을 개선해 주세요.\n\n"
            "## 개선 사항\n\n"
            "1. 이미지 로딩 속도를 개선해 주세요.\n\n"
            "## 수정 조건\n\n"
            "- 기존 디자인과 기능을 유지해 주세요.\n"
            "- 관련 코드만 수정해 주세요.\n"
            "- 수정 후 정상 작동 여부를 확인해 주세요."
        )
    }

    mock_response = SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(
                    content=json.dumps(mock_data)
                )
            )
        ],
        usage=None
    )

    with patch(
        "services.master.client.chat.completions.create",
        new_callable=AsyncMock
    ) as mock_create:

        mock_create.return_value = mock_response

        result = await generate_master_prompt(
            premium
        )

        mock_create.assert_awaited_once()

    assert result["prompt"] == mock_data["prompt"]

    print("[PASS] Mock master generation")


async def test_live_generation(filename: str):

    input_path = Path(filename)

    premium = json.loads(
        input_path.read_text(
            encoding="utf-8"
        )
    )

    result = await generate_master_prompt(
        premium
    )

    validated = MasterPrompt.model_validate(
        result
    )

    assert validated.title.strip()
    assert validated.prompt.strip()

    assert len(validated.prompt) <= 1000, (
        f"Master Prompt 길이 초과: "
        f"{len(validated.prompt)}자"
    )

    assert "## 개선 사항" in validated.prompt
    assert "## 수정 조건" in validated.prompt
    assert "## 검증 방법" not in validated.prompt

    print("[PASS] Master Prompt format validated")
    print("[TEST] Prompt Length:", len(validated.prompt))

    output_dir = BASE_DIR / "test" / "results"

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    audit_type = premium.get(
        "audit_type", "website"
    )

    report_id = input_path.stem.removeprefix(
        f"premium_{audit_type}_"
    )

    output_path = (
        output_dir /
        f"master_{audit_type}_{report_id}.json"
    )

    output_path.write_text(
        json.dumps(
            result,
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )

    print("\n" + "=" * 50)

    print(validated.prompt)

    print("=" * 50)

    print("[PASS] Live master generation")

    print("[TEST] Output:", output_path)


async def main(args):

    test_prepare_data()

    await test_mock_generation()

    if args.ai:

        if not args.file:

            raise ValueError(
                "--ai 사용 시 --file이 필요합니다."
            )

        await test_live_generation(
            args.file
        )

    else:

        print("[SKIP] Live AI test")

    print("\nALL TESTS PASSED")


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--file",
        default=None
    )

    parser.add_argument(
        "--ai",
        action="store_true"
    )

    args = parser.parse_args()

    asyncio.run(main(args))