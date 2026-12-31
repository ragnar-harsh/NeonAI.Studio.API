from __future__ import annotations

from typing import Any

from ddgs import DDGS


def search_web(
    query: str,
    max_results: int = 8,
    region: str = "wt-wt",
    safesearch: str = "moderate",
) -> list[dict[str, Any]]:
    """
    Free DuckDuckGo search via the ddgs package.
    No API key required.
    """
    with DDGS() as ddgs:
        rows = list(
            ddgs.text(
                query,
                region=region,
                safesearch=safesearch,
                max_results=max_results,
            )
        )

    results: list[dict[str, Any]] = []
    for row in rows:
        url = row.get("href") or row.get("url")
        if not url:
            continue
        results.append(
            {
                "title": row.get("title") or "Untitled",
                "url": url,
                "snippet": row.get("body") or row.get("snippet") or "",
            }
        )
    return results