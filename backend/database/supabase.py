import os

from pathlib import Path
from dotenv import load_dotenv
from supabase import create_async_client

BASE_DIR = Path(__file__).resolve().parents[1]

load_dotenv(BASE_DIR / ".env")

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY")
SUPABASE_SCHEMA = os.getenv("SUPABASE_SCHEMA", "qualipage")

supabase = None


async def get_supabase():
    global supabase

    if not SUPABASE_URL or not SUPABASE_KEY:
        raise RuntimeError(
            "Supabase 환경변수가 설정되지 않았습니다."
        )

    if supabase is None:
        supabase = await create_async_client(
            SUPABASE_URL,
            SUPABASE_KEY
        )

    return supabase


async def get_database():
    client = await get_supabase()

    return client.schema(SUPABASE_SCHEMA)