"""
Merge, sort, and format analysis issues into a readable report.
"""

from __future__ import annotations

from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

from reporter.issue import Issue, issues_from_dicts

# Tie-break when line/column match
_PHASE_ORDER = {"lexical": 0, "syntax": 1, "semantic": 2, "static": 3}


def collect_issues(
    lexical: Optional[Sequence[Dict[str, Any]]] = None,
    syntax: Optional[Sequence[Dict[str, Any]]] = None,
    semantic: Optional[Sequence[Dict[str, Any]]] = None,
    static: Optional[Sequence[Dict[str, Any]]] = None,
) -> List[Issue]:
    """
    Build a single list of Issue from phase outputs (each phase may be empty/None).
    """
    out: List[Issue] = []
    for batch in (lexical, syntax, semantic, static):
        if not batch:
            continue
        out.extend(issues_from_dicts(list(batch)))
    return out


def sort_issues(issues: Iterable[Issue]) -> List[Issue]:
    """Sort by line, column, then phase priority."""

    def key(i: Issue) -> Tuple[int, int, int, str]:
        return (
            i.line if i.line > 0 else 10**9,
            i.column if i.column > 0 else 0,
            _PHASE_ORDER.get(i.phase, 99),
            i.message,
        )

    return sorted(issues, key=key)


def format_issue_line(issue: Issue) -> str:
    """One-line summary for an issue."""
    loc = f"{issue.line}" if issue.line > 0 else "?"
    if issue.column > 0:
        loc = f"{loc}:{issue.column}"
    tag = issue.phase
    if issue.category:
        tag = f"{issue.phase}/{issue.category}"
    return f"[{loc}] {tag}: {issue.message}"


def format_report(
    issues: Sequence[Issue],
    *,
    title: str = "Static analysis report",
    source_hint: Optional[str] = None,
) -> str:
    """
    Multi-line human-readable report. Issues should usually be sorted first.
    """
    lines: List[str] = []
    lines.append(title)
    if source_hint:
        lines.append(f"Source: {source_hint}")
    lines.append("-" * min(72, max(40, len(title) + 10)))
    if not issues:
        lines.append("No issues found.")
        return "\n".join(lines)

    lines.append(f"{len(issues)} issue(s):")
    lines.append("")
    for i, issue in enumerate(sort_issues(list(issues)), start=1):
        lines.append(f"  {i}. {format_issue_line(issue)}")
    return "\n".join(lines)


def print_report(
    issues: Sequence[Issue],
    *,
    title: str = "Static analysis report",
    source_hint: Optional[str] = None,
) -> None:
    """Print formatted report to stdout."""
    print(format_report(issues, title=title, source_hint=source_hint))
