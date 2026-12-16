import os

from dotenv import load_dotenv
from supabase import create_client

load_dotenv()

supabase = create_client(
    os.environ["SUPABASE_URL"],
    os.environ["SUPABASE_SERVICE_ROLE_KEY"]
)

supabase.storage.empty_bucket("qualipage-screenshots")

print("[STORAGE] All screenshots deleted.")