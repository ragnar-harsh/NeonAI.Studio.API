from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

import yaml
from pydantic import BaseModel, ConfigDict, Field


class AppSettings(BaseModel):
    name: str = "DeepResearch Agent"
    version: str = "0.1.0"


class LLMSettings(BaseModel):
    provider: str = "groq"
    model: str = "llama-3.1-8b-instant"
    temperature: float = 0.1
    max_tokens: int = 2048
    timeout: int = 60
    max_retries: int = 2
    api_key: Optional[str] = None


class ResearchSettings(BaseModel):
    max_iterations: int = 3
    quality_threshold: int = 85
    max_evidence: int = 40
    evidence_per_source: int = 3
    hitl_enabled: bool = False


class WebSearchSettings(BaseModel):
    enabled: bool = True
    provider: str = "ddgs"
    max_results: int = 8
    region: str = "wt-wt"
    safesearch: str = "moderate"


class AcademicSearchSettings(BaseModel):
    enabled: bool = True
    provider: str = "arxiv"
    max_results: int = 5


class GitHubSearchSettings(BaseModel):
    enabled: bool = True
    max_results: int = 5
    token: Optional[str] = None


class WebExtractSettings(BaseModel):
    enabled: bool = True
    timeout: int = 20
    max_chars: int = 6000


class ToolsSettings(BaseModel):
    web_search: WebSearchSettings = Field(default_factory=WebSearchSettings)
    academic_search: AcademicSearchSettings = Field(default_factory=AcademicSearchSettings)
    github_search: GitHubSearchSettings = Field(default_factory=GitHubSearchSettings)
    web_extract: WebExtractSettings = Field(default_factory=WebExtractSettings)


class StorageSettings(BaseModel):
    sqlite_path: str = "data/checkpoints.sqlite"
    chroma_path: str = "data/chroma"
    chroma_collection: str = "research_evidence"


class BudgetSettings(BaseModel):
    max_searches: int = 30
    max_pages: int = 50
    max_llm_calls: int = 100
    max_execution_seconds: int = 600


class Settings(BaseModel):
    model_config = ConfigDict(extra="ignore")

    app: AppSettings = Field(default_factory=AppSettings)
    llm: LLMSettings = Field(default_factory=LLMSettings)
    research: ResearchSettings = Field(default_factory=ResearchSettings)
    tools: ToolsSettings = Field(default_factory=ToolsSettings)
    storage: StorageSettings = Field(default_factory=StorageSettings)
    budget: BudgetSettings = Field(default_factory=BudgetSettings)


def load_settings() -> Settings:
    root = Path(__file__).resolve().parents[2]
    settings_file = root / "config" / "settings.yaml"

    raw: dict = {}
    if settings_file.exists():
        with settings_file.open("r", encoding="utf-8") as f:
            raw = yaml.safe_load(f) or {}

    # Environment overrides. Never commit secrets.
    if os.getenv("GROQ_API_KEY"):
        raw.setdefault("llm", {})["api_key"] = os.getenv("GROQ_API_KEY")

    if os.getenv("GITHUB_TOKEN"):
        raw.setdefault("tools", {}).setdefault("github_search", {})["token"] = os.getenv(
            "GITHUB_TOKEN"
        )

    return Settings(**raw)


settings = load_settings()