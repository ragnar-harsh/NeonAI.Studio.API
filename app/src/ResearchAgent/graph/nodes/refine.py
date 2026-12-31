from __future__ import annotations

from app.src.ResearchAgent.graph.state import ResearchState


def refine_research(state: ResearchState) -> dict:
    iteration = state.get("iteration", 0) + 1
    existing_tasks = list(state.get("research_tasks", []))

    # Add one targeted task. The router will fan out to the relevant worker.
    new_task = {
        "question": state.get("user_query", ""),
        "source_type": "web",
        "priority": 1,
        "reason": "Quality gate failed; collect additional evidence.",
    }

    return {
        "iteration": iteration,
        "research_tasks": existing_tasks + [new_task],
        "status": "refining",
    }