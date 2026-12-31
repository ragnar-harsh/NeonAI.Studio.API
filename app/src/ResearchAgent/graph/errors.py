from __future__ import annotations

from datetime import datetime, timezone
from typing import Any


def error_record(node: str, tool: str, error: Any, recoverable: bool = True) -> dict:
    if isinstance(error, Exception):
        message = f"{type(error).__name__}: {error}"
    else:
        message = str(error)

    return {
        "node": node,
        "tool": tool,
        "error": message,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "recoverable": recoverable,
    }