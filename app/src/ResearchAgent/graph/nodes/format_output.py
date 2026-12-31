from __future__ import annotations

from app.src.ResearchAgent.graph.state import ResearchState


def format_output(state: ResearchState) -> dict:
    # The final state itself is the API response.
    # This node only finalizes status and ensures errors are not lost.
    if state.get("status") == "rejected":
        return {"status": "rejected"}

    return {"status": "completed"}