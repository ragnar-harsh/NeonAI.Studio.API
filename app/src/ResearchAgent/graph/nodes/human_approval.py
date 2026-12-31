from __future__ import annotations

from langgraph.types import interrupt

from app.src.ResearchAgent.graph.state import ResearchState


def human_approval(state: ResearchState) -> dict:
    """
    Only used when research.hitl_enabled is true.
    Pauses graph execution and waits for Command(resume=...).
    """
    decision = interrupt(
        {
            "type": "research_plan_approval",
            "query": state.get("user_query"),
            "plan": state.get("research_plan"),
            "questions": state.get("research_questions"),
        }
    )

    approved = bool(decision.get("approved")) if isinstance(decision, dict) else bool(decision)
    return {
        "hitl_required": True,
        "hitl_approved": approved,
        "status": "approved" if approved else "rejected",
    }


def human_approval_router(state: ResearchState) -> str:
    if state.get("hitl_approved", True):
        return "route_research"
    return "format_output"