from __future__ import annotations

import re
import uuid

from app.src.ResearchAgent.graph.state import ResearchState
from app.src.ResearchAgent.config.settings import settings


def _split_sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return [p.strip() for p in parts if len(p.strip()) >= 40]


def extract_evidence(state: ResearchState) -> dict:
    existing = list(state.get("evidence", []))
    new_evidence: list[dict] = []

    for source in state.get("sources", []):
        text = source.get("snippet") or source.get("summary") or ""
        if not text:
            continue

        sentences = _split_sentences(text)[: settings.research.evidence_per_source]
        for sentence in sentences:
            new_evidence.append(
                {
                    "id": f"ev_{uuid.uuid4().hex[:12]}",
                    "source_id": source.get("id", ""),
                    "claim": sentence[:500],
                    "supporting_text": sentence[:2000],
                    "source_title": source.get("title", ""),
                    "source_url": source.get("url", ""),
                    "source_type": source.get("source_type", "web"),
                    "relevance_score": 0.7,
                    "credibility_score": source.get("credibility_score", 0.5),
                    "publication_date": source.get("published_at"),
                }
            )

    return {
        "evidence": existing + new_evidence,
        "status": "evidence_extracted",
    }


def rank_evidence(state: ResearchState) -> dict:
    evidence = list(state.get("evidence", []))

    def score(item: dict) -> float:
        return float(item.get("relevance_score", 0.5)) * float(
            item.get("credibility_score", 0.5)
        )

    seen: set[str] = set()
    ranked: list[dict] = []
    for item in sorted(evidence, key=score, reverse=True):
        key = (item.get("claim") or "")[:140].lower()
        if key in seen:
            continue
        seen.add(key)
        ranked.append(item)

    return {
        "evidence": ranked[: settings.research.max_evidence],
        "status": "evidence_ranked",
    }