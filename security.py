"""Two demo companies. Only the server assigns company IDs."""
from pathlib import Path
import os
import secrets

from dotenv import load_dotenv
from fastapi import HTTPException, Security
from fastapi.security import APIKeyHeader

load_dotenv(Path(__file__).with_name(".env"))
KEYS = {
    "company_a": os.getenv("COMPANY_A_API_KEY", "").strip(),
    "company_b": os.getenv("COMPANY_B_API_KEY", "").strip(),
}
if not all(KEYS.values()) or len(set(KEYS.values())) != len(KEYS):
    raise RuntimeError("Set two nonempty, distinct company API keys in .env")

header = APIKeyHeader(name="X-API-Key", auto_error=False)


def identify_company(key: str | None) -> str:
    for company, expected in KEYS.items():
        if key and secrets.compare_digest(key.encode(), expected.encode()):
            return company
    raise HTTPException(401, "Missing or invalid API key",
                        headers={"WWW-Authenticate": "APIKey"})


def current_company(key: str | None = Security(header)) -> str:
    return identify_company(key)
