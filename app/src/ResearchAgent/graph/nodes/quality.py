from __future__ import annotations

from app.src.ResearchAgent.config.settings import settings
from app.src.ResearchAgent.graph.state import ResearchState


def quality_gate(state: ResearchState) -> dict:
    score = 100

    errors = state.get("errors", [])
    score -= min(len(errors) * 4, 24)

    if not state.get("evidence"):
        score -= 30

    if len(state.get("sources", [])) < 3:
        score -= 10

    report = state.get("draft_report") or {}
    if not report.get("sections"):
        score -= 20

    if state.get("citation_errors"):
        score -= 10

    if state.get("validation_errors"):
        score -= 5

    score = max(0, min(100, score))

    iteration = state.get("iteration", 0)
    max_iterations = state.get("max_iterations", settings.research.max_iterations)

    passed = score >= settings.research.quality_threshold or iteration >= max_iterations

    return {
        "quality_score": score,
        "status": "passed" if passed else "needs_refinement",
    }


def quality_router(state: ResearchState) -> str:
    if state.get("status") == "passed":
        return "format_output"
    if state.get("iteration", 0) >= state.get("max_iterations", 3):
        return "format_output"
    return "refine_research"