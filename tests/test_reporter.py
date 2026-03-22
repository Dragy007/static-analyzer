"""Reporter (STEP 5) tests."""

import unittest
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from reporter.issue import Issue
from reporter.report import collect_issues, format_report, sort_issues


class TestReporter(unittest.TestCase):
    def test_collect_and_sort(self):
        issues = collect_issues(
            lexical=[{"line": 2, "column": 1, "type": "lexical", "message": "bad char"}],
            syntax=[{"line": 1, "column": 5, "type": "syntax", "message": "near ;"}],
            semantic=[
                {
                    "line": 3,
                    "column": 0,
                    "type": "semantic",
                    "category": "undeclared",
                    "message": "x",
                }
            ],
            static=[],
        )
        self.assertEqual(len(issues), 3)
        sorted_issues = sort_issues(issues)
        self.assertEqual(sorted_issues[0].line, 1)
        self.assertEqual(sorted_issues[1].line, 2)
        self.assertEqual(sorted_issues[2].line, 3)

    def test_format_report_empty(self):
        s = format_report([], title="Test")
        self.assertIn("No issues", s)
        self.assertIn("Test", s)

    def test_format_report_nonempty(self):
        issues = [
            Issue(1, 2, "semantic", "msg", "duplicate"),
            Issue(1, 1, "lexical", "lex", None),
        ]
        s = format_report(issues)
        self.assertIn("2 issue", s)
        self.assertIn("lexical", s)
        self.assertIn("semantic/duplicate", s)

    def test_issue_from_dict_defaults(self):
        i = Issue.from_dict({"message": "m", "type": "syntax"})
        self.assertEqual(i.line, 0)
        self.assertEqual(i.phase, "syntax")
        self.assertEqual(i.message, "m")


if __name__ == "__main__":
    unittest.main()
