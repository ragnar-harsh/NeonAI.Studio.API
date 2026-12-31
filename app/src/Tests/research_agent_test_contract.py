from app.src.ResearchAgent.config.settings import settings
from app.src.ResearchAgent.graph.state import ResearchState
from app.src.Tools.base import run_tool


def test_settings_load():
    assert settings.app.name == "DeepResearch Agent"
    assert settings.llm.provider == "groq"
    assert settings.research.hitl_enabled is False


def test_tool_failure_is_isolated():
    def failing_tool():
        raise RuntimeError("boom")

    result = run_tool("failing_tool", failing_tool)
    assert result.ok is False
    assert "RuntimeError: boom" in result.error


def test_state_contract_contains_error_channel():
    state: ResearchState = {
        "user_query": "test",
        "sources": [],
        "evidence": [],
        "errors": [],
    }
    assert "errors" in state
    assert "sources" in state