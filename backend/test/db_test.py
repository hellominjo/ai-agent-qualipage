import asyncio
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(BASE_DIR))

from database.supabase import (
    get_database,
    SUPABASE_URL,
    SUPABASE_SCHEMA
)

async def main():

    db = await get_database()

    print("URL:", SUPABASE_URL)
    print("SCHEMA:", SUPABASE_SCHEMA)
    print("REST URL:", db.base_url)

    for table in ["audits", "reports", "orders"]:

        print(f"[TEST] {table}")

        response = await (
            db.table(table)
            .select("id")
            .limit(1)
            .execute()
        )

        print(f"[SUCCESS] {table}: {response.data}")


if __name__ == "__main__":
    asyncio.run(main())