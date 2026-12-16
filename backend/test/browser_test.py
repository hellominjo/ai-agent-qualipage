"""Browser inspection test."""

import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(BASE_DIR))

import asyncio
import json

from services.browser import analyze_browser

TEST_URL = "https://ai-careerhunter.vercel.app/"
MOBILE = False

async def main():

    result = await analyze_browser(
        TEST_URL,
        mobile=MOBILE
    )

    print(
        json.dumps(
            result,
            ensure_ascii=False,
            indent=2
        )
    )


if __name__ == "__main__":
    asyncio.run(main())