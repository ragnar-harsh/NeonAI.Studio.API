from __future__ import annotations

import argparse
import json
import uuid

from langgraph.types import Command

from app.src.ResearchAgent.config.settings import settings
from app.src.ResearchAgent.graph.graph import build_graph


def main() -> None:
    parser = argparse.ArgumentParser(description="DeepResearch Agent CLI")
    parser.add_argument("query", help="Research question")
    parser.add_argument("--thread-id", default=None)
    parser.add_argument(
        "--approve",
        action="store_true",
        help="Used only when HITL is enabled: approve the research plan.",
    )
    args = parser.parse_args()

    graph = build_graph()
    research_id = args.thread_id or f"res_{uuid.uuid4().hex[:8]}"

    initial_state = {
        "user_query": args.query,
        "research_id": research_id,
        "sources": [],
        "evidence": [],
        "errors": [],
        "iteration": 0,
        "max_iterations": settings.research.max_iterations,
    }

    config = {"configurable": {"thread_id": research_id}}

    result = graph.invoke(initial_state, config)

    # HITL pause handling
    if result.get("__interrupt__"):
        print("HITL interrupt:")
        print(json.dumps(result["__interrupt__"], indent=2, default=str))
        if args.approve:
            result = graph.invoke(
                Command(resume={"approved": True}),
                config,
            )
        else:
            print("Re-run with --approve to resume. State is persisted by thread_id.")
            return

    final = {
        "research_id": research_id,
        "status": result.get("status"),
        "quality_score": result.get("quality_score", 0),
        "report": result.get("draft_report", {}),
        "sources": result.get("sources", []),
        "evidence_count": len(result.get("evidence", [])),
        "errors": result.get("errors", []),
        "validation_errors": result.get("validation_errors", []),
        "citation_errors": result.get("citation_errors", []),
    }

    print(json.dumps(final, indent=2, default=str))


if __name__ == "__main__":
    main()