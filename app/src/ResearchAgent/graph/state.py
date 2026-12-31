from __future__ import annotations

import operator
from typing import Annotated, Any, TypedDict


class ErrorRecord(TypedDict, total=False):
    node: str
    tool: str
    error: str
    timestamp: str
    recoverable: bool


class ResearchState(TypedDict, total=False):
    # Request
    user_query: str
    research_id: str

    # Understanding
    research_type: str
    complexity: str
    domain: str
    requires_web: bool
    requires_papers: bool
    requires_technical: bool
    requires_implementation: bool
    requires_comparison: bool

    # Planning
    research_questions: list[str]
    research_tasks: list[dict[str, Any]]
    research_plan: dict[str, Any]

    # Research outputs. These use reducers because research workers may run in parallel.
    sources: Annotated[list[dict[str, Any]], operator.add]
    errors: Annotated[list[ErrorRecord], operator.add]

    # Evidence and analysis
    evidence: list[dict[str, Any]]
    contradictions: list[dict[str, Any]]
    findings: list[dict[str, Any]]

    # Report
    draft_report: dict[str, Any]
    validation_errors: list[str]
    citation_errors: list[str]
    quality_score: int

    # Control
    iteration: int
    max_iterations: int
    status: str
    hitl_required: bool
    hitl_approved: bool