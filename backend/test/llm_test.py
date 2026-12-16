import os
import asyncio

from dotenv import load_dotenv
from openai import AsyncOpenAI

load_dotenv()

client = AsyncOpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL")
)


async def main():

    print("BASE URL:", client.base_url)
    print("MODEL:", os.getenv("OPENAI_MODEL"))
    print(
        "API KEY:",
        bool(os.getenv("OPENAI_API_KEY"))
    )

    response = await client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL"),
        messages=[
            {
                "role": "user",
                "content": "QualiPage API 연결 테스트입니다."
            }
        ]
    )

    print(response.choices[0].message.content)


if __name__ == "__main__":
    asyncio.run(main())