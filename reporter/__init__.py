"""Structured diagnostics and readable reports (STEP 5)."""

from reporter.issue import Issue, issues_from_dicts
from reporter.report import collect_issues, format_issue_line, format_report, print_report, sort_issues

__all__ = [
    "Issue",
    "issues_from_dicts",
    "collect_issues",
    "sort_issues",
    "format_issue_line",
    "format_report",
    "print_report",
]
