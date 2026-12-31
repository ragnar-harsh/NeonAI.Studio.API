from __future__ import annotations

from app.src.ResearchAgent.graph.state import ResearchState


def validate_report(state: ResearchState) -> dict:
    report = state.get("draft_report") or {}
    validation_errors: list[str] = []
    citation_errors: list[str] = []

    if not report.get("executive_summary"):
        validation_errors.append("Missing executive summary.")

    if not report.get("sections"):
        validation_errors.append("Report has no sections.")

    if not state.get("evidence"):
        validation_errors.append("No evidence was collected.")

    source_ids = {s.get("id") for s in state.get("sources", []) if s.get("id")}
    for section in report.get("sections", []):
        for citation in section.get("citations", []):
            if source_ids and citation not in source_ids:
                citation_errors.append(
                    f"Section '{section.get('heading')}' cites unknown source id '{citation}'."
                )

    return {
        "validation_errors": validation_errors,
        "citation_errors": citation_errors,
        "status": "validated",
    }