import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "")
MAX_ROWS = max(1, min(int(os.getenv("MAX_ROWS", "100")), 1000))
QUERY_TIMEOUT_MS = max(100, int(os.getenv("QUERY_TIMEOUT_MS", "5000")))
ALLOWED_SCHEMAS = {
    item.strip()
    for item in os.getenv("ALLOWED_SCHEMAS", "public").split(",")
    if item.strip()
}

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL is missing. Copy .env.example to .env and configure it.")
