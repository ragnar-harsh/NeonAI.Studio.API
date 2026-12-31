from __future__ import annotations

from typing import Any, Optional

from pydantic import BaseModel, Field


class QueryAnalysis(BaseModel):
    research_type: str = "general"
    complexity: str = "medium"
    domain: str = "general"
    requires_web: bool = True
    requires_papers: bool = False
    requires_technical: bool = False
    requires_implementation: bool = False
    requires_comparison: bool = False
    confidence: float = 0.5


class ResearchTask(BaseModel):
    question: str
    source_type: str = "web"  # web | academic | technical
    priority: int = 1
    reason: str = ""


class ResearchPlan(BaseModel):
    objective: str
    questions: list[str] = Field(default_factory=list)
    tasks: list[ResearchTask] = Field(default_factory=list)
    source_types: list[str] = Field(default_factory=list)


class Source(BaseModel):
    id: str
    title: str
    url: str
    source_type: str
    snippet: str = ""
    credibility_score: float = 0.5
    published_at: Optional[str] = None


class Evidence(BaseModel):
    id: str
    source_id: str
    claim: str
    supporting_text: str
    source_title: str = ""
    source_url: str = ""
    source_type: str = "web"
    relevance_score: float = 0.5
    credibility_score: float = 0.5
    publication_date: Optional[str] = None


class Contradiction(BaseModel):
    claim_a: str
    claim_b: str
    source_a: str = ""
    source_b: str = ""
    resolution: str = "Unresolved"


class ContradictionList(BaseModel):
    contradictions: list[Contradiction] = Field(default_factory=list)


class ReportSection(BaseModel):
    heading: str
    content: str
    citations: list[str] = Field(default_factory=list)


class ImplementationStep(BaseModel):
    step: str
    description: str
    code: Optional[str] = None


class SourceRef(BaseModel):
    id: str
    title: str
    url: str
    source_type: str


class ResearchReport(BaseModel):
    title: str
    executive_summary: str
    key_findings: list[str] = Field(default_factory=list)
    sections: list[ReportSection] = Field(default_factory=list)
    recommendations: list[str] = Field(default_factory=list)
    implementation_steps: list[ImplementationStep] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)
    sources: list[SourceRef] = Field(default_factory=list)


class FinalResponse(BaseModel):
    research_id: str
    status: str
    quality_score: int = 0
    report: dict[str, Any] = Field(default_factory=dict)
    sources: list[dict[str, Any]] = Field(default_factory=list)
    evidence_count: int = 0
    errors: list[dict[str, Any]] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)