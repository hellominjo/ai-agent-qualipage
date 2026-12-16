"""Prompt loader."""

from pathlib import Path
from typing import Literal


BASE_DIR = Path(__file__).resolve().parents[1]

PROMPT_DIR = BASE_DIR / "prompts"


def load_prompt(
    audit_type: Literal["website", "vibe"],
    prompt_type: Literal["analysis", "vision", "master"]
) -> str:

    if audit_type not in ("website", "vibe"):
        raise ValueError("Invalid audit type")

    if prompt_type not in ("analysis", "vision", "master"):
        raise ValueError("Invalid prompt type")

    common_path = (
        PROMPT_DIR / "common" / "system.txt"
    )

    prompt_path = (
        PROMPT_DIR / audit_type / f"{prompt_type}.txt"
    )

    common = common_path.read_text(
        encoding="utf-8"
    )

    prompt = prompt_path.read_text(
        encoding="utf-8"
    )

    return f"{common}\n\n{prompt}"