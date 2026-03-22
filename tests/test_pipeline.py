"""Integration tests for the full pipeline."""

import unittest
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from pipeline import analyze_source, has_issues


class TestPipeline(unittest.TestCase):
    def test_clean_program(self):
        # Empty translation unit — no declarations, no diagnostics.
        src = ""
        issues = analyze_source(src)
        self.assertFalse(has_issues(issues))

    def test_lexical_and_semantic_combined(self):
        src = "int x;\nx = y;"
        issues = analyze_source(src)
        self.assertTrue(has_issues(issues))
        phases = {i.phase for i in issues}
        self.assertIn("semantic", phases)

    def test_static_unused(self):
        src = "int u;"
        issues = analyze_source(src)
        self.assertTrue(any(i.phase == "static" for i in issues))


if __name__ == "__main__":
    unittest.main()
