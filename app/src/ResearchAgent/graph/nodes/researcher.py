from __future__ import annotations

import uuid

from app.src.ResearchAgent.config.settings import settings
from app.src.ResearchAgent.graph.errors import error_record
from app.src.ResearchAgent.graph.state import ResearchState
from app.src.Tools.academic_search import search_arxiv
from app.src.Tools.base import run_tool
from app.src.Tools.github_search import search_github
from app.src.Tools.web_search import search_web


def _source_from_row(row: dict, source_type: str, credibility: float) -> dict:
    return {
        "id": f"src_{uuid.uuid4().hex[:12]}",
        "title": row.get("title") or "Untitled",
        "url": row.get("url") or "",
        "snippet": row.get("snippet") or "",
        "source_type": source_type,
        "credibility_score": credibility,
        "published_at": row.get("published_at"),
    }


def _questions(state: ResearchState, source_type: str) -> list[str]:
    tasks = [
        t
        for t in state.get("research_tasks", [])
        if t.get("source_type") == source_type
    ]
    questions = [t.get("question") for t in tasks if t.get("question")]
    if questions:
        return questions
    return state.get("research_questions", [])[:3]


def web_research(state: ResearchState) -> dict:
    if not settings.tools.web_search.enabled:
        return {
            "status": "web_research_disabled",
            "errors": [
                error_record(
                    "web_research",
                    "web_search",
                    "Web search is disabled in configuration.",
                    recoverable=True,
                )
            ],
        }

    sources: list[dict] = []
    errors: list[dict] = []

    for question in _questions(state, "web")[:3]:
        result = run_tool(
            "web_search",
            search_web,
            question,
            settings.tools.web_search.max_results,
            settings.tools.web_search.region,
            settings.tools.web_search.safesearch,
        )
        if not result.ok:
            errors.append(error_record("web_research", "web_search", result.error))
            continue

        for row in result.data or []:
            sources.append(_source_from_row(row, "web", 0.6))

    return {
        "sources": sources,
        "errors": errors,
        "status": "web_research_done",
    }


def academic_research(state: ResearchState) -> dict:
    if not settings.tools.academic_search.enabled:
        return {
            "status": "academic_research_disabled",
            "errors": [
                error_record(
                    "academic_research",
                    "academic_search",
                    "Academic search is disabled in configuration.",
                    recoverable=True,
                )
            ],
        }

    sources: list[dict] = []
    errors: list[dict] = []

    for question in _questions(state, "academic")[:3]:
        result = run_tool(
            "academic_search",
            search_arxiv,
            question,
            settings.tools.academic_search.max_results,
        )
        if not result.ok:
            errors.append(error_record("academic_research", "academic_search", result.error))
            continue

        for row in result.data or []:
            sources.append(_source_from_row(row, "academic", 0.95))

    return {
        "sources": sources,
        "errors": errors,
        "status": "academic_research_done",
    }


def technical_research(state: ResearchState) -> dict:
    if not settings.tools.github_search.enabled:
        return {
            "status": "technical_research_disabled",
            "errors": [
                error_record(
                    "technical_research",
                    "github_search",
                    "GitHub search is disabled in configuration.",
                    recoverable=True,
                )
            ],
        }

    sources: list[dict] = []
    errors: list[dict] = []

    for question in _questions(state, "technical")[:3]:
        result = run_tool(
            "github_search",
            search_github,
            question,
            settings.tools.github_search.max_results,
            settings.tools.github_search.token,
        )
        if not result.ok:
            errors.append(error_record("technical_research", "github_search", result.error))
            continue

        for row in result.data or []:
            sources.append(_source_from_row(row, "technical", 0.8))

    return {
        "sources": sources,
        "errors": errors,
        "status": "technical_research_done",
    }