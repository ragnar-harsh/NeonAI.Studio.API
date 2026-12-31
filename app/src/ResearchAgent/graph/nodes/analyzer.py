from __future__ import annotations

import json

from app.src.ResearchAgent.graph.errors import error_record
from app.src.ResearchAgent.graph.state import ResearchState
from app.src.ResearchAgent.models.research import QueryAnalysis
from app.src.Prompts.research_prompts import ANALYZER_SYSTEM
from app.src.ResearchAgent.services.llm import structured_invoke


def analyze_query(state: ResearchState) -> dict:
    query = state.get("user_query", "")
    try:
        analysis = structured_invoke(
            QueryAnalysis,
            ANALYZER_SYSTEM,
            f"User query:\n{query}",
        )
        return {
            **analysis.model_dump(),
            "status": "analyzed",
        }
    except Exception as exc:  # noqa: BLE001
        # Deterministic fallback so the workflow continues.
        return {
            "research_type": "general",
            "complexity": "medium",
            "domain": "general",
            "requires_web": True,
            "requires_papers": False,
            "requires_technical": False,
            "requires_implementation": False,
            "requires_comparison": False,
            "status": "analyzed_with_fallback",
            "errors": [
                error_record(
                    "analyze_query",
                    "ChatGroq/structured_output",
                    exc,
                )
            ],
        }