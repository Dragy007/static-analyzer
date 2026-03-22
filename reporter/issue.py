"""
Normalized issue record for all analysis phases.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional


@dataclass(frozen=True)
class Issue:
    """Single diagnostic: line/column, phase, message, optional category."""

    line: int
    column: int
    phase: str  # lexical | syntax | semantic | static
    message: str
    category: Optional[str] = None

    @staticmethod
    def from_dict(d: Dict[str, Any]) -> "Issue":
        return Issue(
            line=int(d.get("line") or 0),
            column=int(d.get("column") or 0),
            phase=str(d.get("type", "unknown")),
            message=str(d.get("message", "")),
            category=d.get("category") if d.get("category") is not None else None,
        )


def issues_from_dicts(items: List[Dict[str, Any]]) -> List[Issue]:
    return [Issue.from_dict(x) for x in items]
