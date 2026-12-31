from __future__ import annotations

from typing import Any

import httpx
from bs4 import BeautifulSoup


def extract_web_page(url: str, timeout: int = 20, max_chars: int = 6000) -> dict[str, Any]:
    """
    Free page extraction. Useful when a search snippet is not enough.
    """
    response = httpx.get(
        url,
        timeout=timeout,
        follow_redirects=True,
        headers={"User-Agent": "DeepResearchAgent/0.1"},
    )
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()

    text = " ".join(soup.get_text(" ").split())
    return {
        "url": url,
        "title": soup.title.string.strip() if soup.title and soup.title.string else "",
        "content": text[:max_chars],
    }