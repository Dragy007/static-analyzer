"""Static analysis (STEP 4) tests."""

import unittest
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from analyzer.static import analyze
from parser.parser import parse


class TestStatic(unittest.TestCase):
    def test_unused_never_read(self):
        src = "int x;"
        ast, _ = parse(src)
        errs = analyze(ast)
        self.assertTrue(any(e["category"] == "unused_variable" and "x" in e["message"] for e in errs))

    def test_assigned_but_never_read(self):
        src = "int x;\nx = 1;"
        ast, _ = parse(src)
        errs = analyze(ast)
        self.assertTrue(any(e["category"] == "unused_variable" for e in errs))

    def test_read_counts_as_used(self):
        src = "int x;\nint y;\ny = x + 1;"
        ast, _ = parse(src)
        errs = analyze(ast)
        unused = [e for e in errs if e["category"] == "unused_variable"]
        self.assertTrue(any("y" in e["message"] for e in unused))
        self.assertFalse(any("x" in e["message"] for e in unused))

    def test_infinite_while_and_unreachable(self):
        src = "while (1) { }\nint z;"
        ast, _ = parse(src)
        errs = analyze(ast)
        cats = {e["category"] for e in errs}
        self.assertIn("infinite_loop", cats)
        self.assertIn("unreachable", cats)

    def test_while_not_infinite_when_unknown(self):
        src = "int x;\nwhile (x) { x = 1; }"
        ast, _ = parse(src)
        errs = analyze(ast)
        self.assertFalse(any(e["category"] == "infinite_loop" for e in errs))


if __name__ == "__main__":
    unittest.main()
