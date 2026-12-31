from __future__ import annotations

import xml.etree.ElementTree as ET
from typing import Any

import httpx

ARXIV_NS = {"a": "http://www.w3.org/2005/Atom"}


def search_arxiv(query: str, max_results: int = 5) -> list[dict[str, Any]]:
    """
    Free arXiv API. No API key required.
    """
    url = "https://export.arxiv.org/api/query"
    params = {
        "search_query": f"all:{query}",
        "start": 0,
        "max_results": max_results,
    }

    response = httpx.get(url, params=params, timeout=30.0)
    response.raise_for_status()

    root = ET.fromstring(response.text)
    results: list[dict[str, Any]] = []

    for entry in root.findall("a:entry", ARXIV_NS):
        title_el = entry.find("a:title", ARXIV_NS)
        summary_el = entry.find("a:summary", ARXIV_NS)
        id_el = entry.find("a:id", ARXIV_NS)
        published_el = entry.find("a:published", ARXIV_NS)

        title = " ".join((title_el.text or "").split()) if title_el is not None else "Untitled"
        summary = " ".join((summary_el.text or "").split()) if summary_el is not None else ""
        link = id_el.text if id_el is not None else ""
        published = published_el.text if published_el is not None else None

        if not link:
            continue

        results.append(
            {
                "title": title,
                "url": link,
                "snippet": summary[:1200],
                "published_at": published,
            }
        )

    return results