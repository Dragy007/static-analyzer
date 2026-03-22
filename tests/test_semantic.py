"""Semantic analysis tests."""

import unittest
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from parser.parser import parse
from semantic.checker import analyze


class TestSemantic(unittest.TestCase):
    def test_ok_widening(self):
        src = "float f;\nf = 1;"
        ast, syn = parse(src)
        self.assertEqual(syn, [])
        errs = analyze(ast)
        self.assertEqual(errs, [])

    def test_undeclared_assign(self):
        src = "x = 1;"
        ast, _ = parse(src)
        errs = analyze(ast)
        self.assertTrue(any(e["category"] == "undeclared" for e in errs))

    def test_undeclared_in_expr(self):
        src = "int a;\na = b + 1;"
        ast, _ = parse(src)
        errs = analyze(ast)
        self.assertTrue(any("b" in e["message"] and e["category"] == "undeclared" for e in errs))

    def test_duplicate_in_scope(self):
        src = "int a;\nint a;"
        ast, _ = parse(src)
        errs = analyze(ast)
        self.assertTrue(any(e["category"] == "duplicate" for e in errs))

    def test_shadowing_outer_allowed(self):
        src = "int a;\n{ int a; a = 1; }"
        ast, _ = parse(src)
        errs = analyze(ast)
        self.assertEqual(errs, [])

    def test_type_mismatch_assign(self):
        src = "int x;\nx = 3.14;"
        ast, _ = parse(src)
        errs = analyze(ast)
        self.assertTrue(any(e["category"] == "type" for e in errs))

    def test_type_mismatch_init(self):
        src = "int x = 3.14;"
        ast, _ = parse(src)
        errs = analyze(ast)
        self.assertTrue(any(e["category"] == "type" for e in errs))

    def test_mod_requires_int(self):
        src = "int x; float y; int z;\nz = x % y;"
        ast, _ = parse(src)
        errs = analyze(ast)
        self.assertTrue(any(e["category"] == "type" and "%" in e["message"] for e in errs))


if __name__ == "__main__":
    unittest.main()
