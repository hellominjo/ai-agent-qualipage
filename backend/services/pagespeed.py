"""PageSpeed API integration."""
import os
import httpx
from dotenv import load_dotenv

load_dotenv()

API_URL = (
    "https://www.googleapis.com/"
    "pagespeedonline/v5/runPagespeed"
)


async def analyze_pagespeed(url: str, strategy="mobile"):
    params = [
        ("url", url),
        ("strategy", strategy),
        ("category", "performance"),
        ("category", "accessibility"),
        ("category", "seo"),
        ("category", "best-practices"),
    ]

    api_key = os.getenv("GOOGLE_PAGESPEED_API_KEY")

    if api_key:
        params.append(("key", api_key))

    async with httpx.AsyncClient(timeout=120) as client:
        response = await client.get(
            API_URL,
            params=params
        )
        response.raise_for_status()

    data = response.json()
    result = data["lighthouseResult"]
    categories = result["categories"]
    audits = result["audits"]

    scores = {
        key: round(value["score"] * 100)
        if value.get("score") is not None else None
        for key, value in categories.items()
    }

    issues = [
        {
            "id": key,
            "title": audit.get("title"),
            "description": audit.get("description"),
            "score": audit.get("score"),
            "value": audit.get("displayValue"),
        }
        for key, audit in audits.items()
        if audit.get("score") is not None
        and audit["score"] < 0.9
    ]

    return {
        "url": url,
        "strategy": strategy,
        "scores": scores,
        "issues": issues
    }