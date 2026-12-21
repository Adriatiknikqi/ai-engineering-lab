"""Run after starting a fresh local API. Never prints keys."""
import requests
from security import KEYS


def check(company, expected, **extra):
    headers = {"X-API-Key": KEYS[company]} if company else {}
    response = requests.post(
        "http://127.0.0.1:8000/ask", headers=headers,
        json={"question": "How many days of paid annual leave do full-time employees receive per calendar year?", **extra},
        timeout=210, allow_redirects=False,
    )
    print(company or "No key", response.status_code)
    if response.status_code != expected:
        raise RuntimeError(f"Expected HTTP {expected}")
    if expected == 200:
        result = response.json()
        files = {s["file"] for s in result["sources"]}
        target = "sample.pdf" if company == "company_a" else "company_b.pdf"
        if not files:
            raise RuntimeError("No sources retrieved. Check ingestion and similarity scores.")
        if files != {target}:
            raise RuntimeError("Unexpected source. Stop and check company filtering.")
        print(target, result["answer"])


if __name__ == "__main__":
    for tenant in ("company_a", "company_b", "company_a", "company_b"):
        check(tenant, 200)
    check("company_a", 422, company_id="company_b")
    check(None, 401)
    print("Source and status checks passed. Check answers manually for 25 and 30 days.")
