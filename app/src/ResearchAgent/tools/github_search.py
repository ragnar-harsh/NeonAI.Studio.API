from __future__ import annotations

from typing import Any, Optional

import httpx


def search_github(
    query: str,
    max_results: int = 5,
    token: Optional[str] = None,
) -> list[dict[str, Any]]:
    """
    Free GitHub Search API. Unauthenticated requests are rate-limited.
    """
    headers = {"Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    response = httpx.get(
        "https://api.github.com/search/repositories",
        params={
            "q": query,
            "sort": "stars",
            "order": "desc",
            "per_page": max_results,
        },
        headers=headers,
        timeout=30.0,
    )
    response.raise_for_status()
    payload = response.json()

    results: list[dict[str, Any]] = []
    for item in payload.get("items", []):
        results.append(
            {
                "title": item.get("full_name") or "GitHub repository",
                "url": item.get("html_url") or "",
                "snippet": item.get("description") or "",
                "stars": item.get("stargazers_count", 0),
                "updated_at": item.get("updated_at"),
            }
        )
    return results