
import os
import asyncio
import base64

from pathlib import Path
from dotenv import load_dotenv
from openai import AsyncOpenAI, APIStatusError

BASE_DIR = Path(__file__).resolve().parents[1]

# load_dotenv(BASE_DIR / ".env")

load_dotenv()

MODEL = (
    os.getenv("OPENAI_VISION_MODEL")
    or os.getenv("OPENAI_MODEL")
)

client = AsyncOpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL"),
    timeout=float(os.getenv("OPENAI_TIMEOUT", "90"))
)

async def main():

    screenshot_dir = (
        BASE_DIR / "storage" / "screenshots"
    )

    print(screenshot_dir)

    files = list(screenshot_dir.glob("*.png"))

    if not files:
        print("스크린샷 파일이 없습니다.")
        return

    image_path = max(
        files,
        key=lambda p: p.stat().st_mtime
    )

    encoded = base64.b64encode(
        image_path.read_bytes()
    ).decode("utf-8")

    print("BASE URL:", client.base_url)
    print("MODEL:", MODEL)
    print("IMAGE:", image_path.name)

    try:
        response = await client.chat.completions.create(
            model=MODEL,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": (
                                "이 웹사이트 이미지의 "
                                "UI/UX를 간단히 분석해 줘."
                            )
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": (
                                    "data:image/png;base64,"
                                    + encoded
                                )
                            }
                        }
                    ]
                }
            ]
        )

        print(response.choices[0].message.content)

    except APIStatusError as e:
        print("STATUS:", e.status_code)
        print("URL:", e.response.request.url)
        print("ERROR:", e.response.text)


if __name__ == "__main__":
    asyncio.run(main())
