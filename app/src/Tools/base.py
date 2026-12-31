from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable


@dataclass
class ToolResult:
    ok: bool
    data: Any = None
    error: str | None = None


def run_tool(name: str, fn: Callable, *args, **kwargs) -> ToolResult:
    """
    Every external tool call goes through this wrapper.
    A failing tool never raises into the graph.
    """
    try:
        return ToolResult(ok=True, data=fn(*args, **kwargs))
    except Exception as exc:  # noqa: BLE001 - intentionally broad for tool isolation
        return ToolResult(ok=False, data=None, error=f"{name}: {type(exc).__name__}: {exc}")