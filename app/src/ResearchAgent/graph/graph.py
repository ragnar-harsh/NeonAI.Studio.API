from __future__ import annotations

import sqlite3
from pathlib import Path

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph

from app.src.ResearchAgent.config.settings import settings
from app.src.ResearchAgent.graph.nodes.analyzer import analyze_query
from app.src.ResearchAgent.graph.nodes.contradictions import detect_contradictions
from app.src.ResearchAgent.graph.nodes.evidence import extract_evidence, rank_evidence
from app.src.ResearchAgent.graph.nodes.format_output import format_output
from app.src.ResearchAgent.graph.nodes.human_approval import human_approval, human_approval_router
from app.src.ResearchAgent.graph.nodes.planner import create_research_plan
from app.src.ResearchAgent.graph.nodes.quality import quality_gate, quality_router
from app.src.ResearchAgent.graph.nodes.refine import refine_research
from app.src.ResearchAgent.graph.nodes.researcher import (
    academic_research,
    technical_research,
    web_research,
)
from app.src.ResearchAgent.graph.nodes.synthesis import synthesize_report
from app.src.ResearchAgent.graph.nodes.validator import validate_report
from app.src.ResearchAgent.graph.state import ResearchState


def route_research_node(state: ResearchState) -> dict:
    return {"status": "routed"}


def route_research_condition(state: ResearchState) -> list[str]:
    routes: list[str] = []

    tasks = state.get("research_tasks", [])
    source_types = {t.get("source_type") for t in tasks if t.get("source_type")}

    if state.get("requires_web") or "web" in source_types:
        routes.append("web_research")

    if state.get("requires_papers") or "academic" in source_types:
        routes.append("academic_research")

    if state.get("requires_technical") or "technical" in source_types:
        routes.append("technical_research")

    if not routes:
        routes.append("extract_evidence")

    return routes


def build_graph():
    builder = StateGraph(ResearchState)

    builder.add_node("analyze_query", analyze_query)
    builder.add_node("create_research_plan", create_research_plan)
    builder.add_node("route_research", route_research_node)
    builder.add_node("web_research", web_research)
    builder.add_node("academic_research", academic_research)
    builder.add_node("technical_research", technical_research)
    builder.add_node("extract_evidence", extract_evidence)
    builder.add_node("rank_evidence", rank_evidence)
    builder.add_node("detect_contradictions", detect_contradictions)
    builder.add_node("synthesize_report", synthesize_report)
    builder.add_node("validate_report", validate_report)
    builder.add_node("quality_gate", quality_gate)
    builder.add_node("refine_research", refine_research)
    builder.add_node("format_output", format_output)

    builder.add_edge(START, "analyze_query")
    builder.add_edge("analyze_query", "create_research_plan")

    if settings.research.hitl_enabled:
        builder.add_node("human_approval", human_approval)
        builder.add_edge("create_research_plan", "human_approval")
        builder.add_conditional_edges(
            "human_approval",
            human_approval_router,
            {
                "route_research": "route_research",
                "format_output": "format_output",
            },
        )
    else:
        builder.add_edge("create_research_plan", "route_research")

    builder.add_conditional_edges(
        "route_research",
        route_research_condition,
        {
            "web_research": "web_research",
            "academic_research": "academic_research",
            "technical_research": "technical_research",
            "extract_evidence": "extract_evidence",
        },
    )

    builder.add_edge("web_research", "extract_evidence")
    builder.add_edge("academic_research", "extract_evidence")
    builder.add_edge("technical_research", "extract_evidence")

    builder.add_edge("extract_evidence", "rank_evidence")
    builder.add_edge("rank_evidence", "detect_contradictions")
    builder.add_edge("detect_contradictions", "synthesize_report")
    builder.add_edge("synthesize_report", "validate_report")
    builder.add_edge("validate_report", "quality_gate")

    builder.add_conditional_edges(
        "quality_gate",
        quality_router,
        {
            "format_output": "format_output",
            "refine_research": "refine_research",
        },
    )

    builder.add_edge("refine_research", "route_research")
    builder.add_edge("format_output", END)

    sqlite_path = Path(settings.storage.sqlite_path)
    sqlite_path.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(str(sqlite_path), check_same_thread=False)
    checkpointer = SqliteSaver(conn)

    return builder.compile(checkpointer=checkpointer)