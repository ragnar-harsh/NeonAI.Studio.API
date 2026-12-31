from __future__ import annotations

import json

from app.src.ResearchAgent.graph.errors import error_record
from app.src.ResearchAgent.graph.state import ResearchState
from app.src.ResearchAgent.models.research import ContradictionList
from app.src.Prompts.research_prompts import CONTRADICTION_SYSTEM
from app.src.ResearchAgent.services.llm import structured_invoke


def detect_contradictions(state: ResearchState) -> dict:
    evidence = state.get("evidence", [])[:40]
    if len(evidence) < 2:
        return {"contradictions": [], "status": "no_contradictions_checked"}

    payload = [
        {
            "id": e.get("id"),
            "claim": e.get("claim"),
            "source_title": e.get("source_title"),
            "source_type": e.get("source_type"),
        }
        for e in evidence
    ]

    try:
        result = structured_invoke(
            ContradictionList,
            CONTRADICTION_SYSTEM,
            f"Evidence:\n{json.dumps(payload, indent=2)}",
        )
        return {
            "contradictions": [c.model_dump() for c in result.contradictions],
            "status": "contradictions_checked",
        }
    except Exception as exc:  # noqa: BLE001
        return {
            "contradictions": [],
            "status": "contradiction_check_failed",
            "errors": [
                error_record(
                    "detect_contradictions",
                    "ChatGroq/structured_output",
                    exc,
                )
            ],
        }