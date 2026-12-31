from __future__ import annotations

import json

from app.src.ResearchAgent.graph.errors import error_record
from app.src.ResearchAgent.graph.state import ResearchState
from app.src.ResearchAgent.models.research import ResearchPlan
from app.src.Prompts.research_prompts import PLANNER_SYSTEM
from app.src.ResearchAgent.services.llm import structured_invoke


def create_research_plan(state: ResearchState) -> dict:
    query = state.get("user_query", "")
    analysis = {
        "research_type": state.get("research_type"),
        "complexity": state.get("complexity"),
        "requires_web": state.get("requires_web"),
        "requires_papers": state.get("requires_papers"),
        "requires_technical": state.get("requires_technical"),
        "requires_implementation": state.get("requires_implementation"),
        "requires_comparison": state.get("requires_comparison"),
    }

    try:
        plan = structured_invoke(
            ResearchPlan,
            PLANNER_SYSTEM,
            f"User query:\n{query}\n\nAnalysis:\n{json.dumps(analysis, indent=2)}",
        )
        tasks = [task.model_dump() for task in plan.tasks]
        if not tasks:
            tasks = [
                {
                    "question": query,
                    "source_type": "web",
                    "priority": 1,
                    "reason": "Fallback task because planner returned no tasks.",
                }
            ]
        return {
            "research_plan": plan.model_dump(),
            "research_questions": plan.questions or [query],
            "research_tasks": tasks,
            "status": "planned",
        }
    except Exception as exc:  # noqa: BLE001
        fallback_tasks = [
            {
                "question": query,
                "source_type": "web",
                "priority": 1,
                "reason": "Planner failed; fallback to web research.",
            }
        ]
        return {
            "research_plan": {"objective": query, "questions": [query], "tasks": fallback_tasks},
            "research_questions": [query],
            "research_tasks": fallback_tasks,
            "status": "planned_with_fallback",
            "errors": [
                error_record(
                    "create_research_plan",
                    "ChatGroq/structured_output",
                    exc,
                )
            ],
        }