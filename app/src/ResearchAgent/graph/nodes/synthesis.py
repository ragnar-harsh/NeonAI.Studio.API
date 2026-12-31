from __future__ import annotations

import json

from app.src.ResearchAgent.graph.errors import error_record
from app.src.ResearchAgent.graph.state import ResearchState
from app.src.ResearchAgent.models.research import (
    ImplementationStep,
    ReportSection,
    ResearchReport,
    SourceRef,
)
from app.src.Prompts.research_prompts import SYNTHESIS_SYSTEM
from app.src.ResearchAgent.services.llm import structured_invoke


def synthesize_report(state: ResearchState) -> dict:
    evidence = state.get("evidence", [])[:40]
    contradictions = state.get("contradictions", [])

    payload = {
        "user_query": state.get("user_query"),
        "research_type": state.get("research_type"),
        "research_plan": state.get("research_plan"),
        "research_questions": state.get("research_questions"),
        "evidence": evidence,
        "contradictions": contradictions,
    }

    try:
        report = structured_invoke(
            ResearchReport,
            SYNTHESIS_SYSTEM,
            f"Input:\n{json.dumps(payload, indent=2, default=str)}",
        )
        return {
            "draft_report": report.model_dump(),
            "status": "synthesized",
        }
    except Exception as exc:  # noqa: BLE001
        # Deterministic fallback report so the workflow still returns something useful.
        findings = [e.get("claim", "") for e in evidence[:5] if e.get("claim")]
        sources = [
            SourceRef(
                id=e.get("source_id", ""),
                title=e.get("source_title", ""),
                url=e.get("source_url", ""),
                source_type=e.get("source_type", "web"),
            )
            for e in evidence[:10]
            if e.get("source_id")
        ]

        fallback = ResearchReport(
            title=f"Research Report: {state.get('user_query', 'Untitled')[:100]}",
            executive_summary=(
                "Fallback report generated because the synthesis model call failed. "
                "The evidence below is still available for manual review."
            ),
            key_findings=findings,
            sections=[
                ReportSection(
                    heading="Collected Evidence",
                    content="\n".join(findings) or "No evidence was collected.",
                    citations=[e.get("id", "") for e in evidence[:5]],
                )
            ],
            recommendations=[],
            implementation_steps=[
                ImplementationStep(
                    step="Review errors",
                    description="Inspect the errors array and retry synthesis after fixing the LLM call.",
                )
            ],
            limitations=["Synthesis LLM call failed; this is a deterministic fallback."],
            sources=sources,
        )
        return {
            "draft_report": fallback.model_dump(),
            "status": "synthesized_with_fallback",
            "errors": [
                error_record(
                    "synthesize_report",
                    "ChatGroq/structured_output",
                    exc,
                )
            ],
        }