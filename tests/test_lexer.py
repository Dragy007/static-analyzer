"""Unit tests for the lexical analyzer."""

import unittest
import sys
from pathlib import Path

# Allow `python tests/test_lexer.py` from project root.
_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from lexer.lexer import Token, format_token_stream, tokenize


class TestLexer(unittest.TestCase):
    def test_keywords_and_id(self):
        src = "int x; float iffy;"
        toks, errs = tokenize(src)
        self.assertEqual(errs, [])
        types = [t.type for t in toks]
        self.assertEqual(
            types,
            ["INT", "IDENTIFIER", "SEMI", "FLOAT", "IDENTIFIER", "SEMI"],
        )
        self.assertEqual(toks[1].value, "x")
        self.assertEqual(toks[4].value, "iffy")

    def test_operators(self):
        src = "a == b && c != d || e <= f >= g"
        toks, errs = tokenize(src)
        self.assertEqual(errs, [])
        self.assertEqual(
            [t.type for t in toks],
            [
                "IDENTIFIER",
                "EQ",
                "IDENTIFIER",
                "AND",
                "IDENTIFIER",
                "NE",
                "IDENTIFIER",
                "OR",
                "IDENTIFIER",
                "LE",
                "IDENTIFIER",
                "GE",
                "IDENTIFIER",
            ],
        )

    def test_literals(self):
        src = "0 42 3.14 1. .5 1e3 2E-2"
        toks, errs = tokenize(src)
        self.assertEqual(errs, [])
        self.assertEqual(
            [t.type for t in toks],
            [
                "INT_LIT",
                "INT_LIT",
                "FLOAT_LIT",
                "FLOAT_LIT",
                "FLOAT_LIT",
                "FLOAT_LIT",
                "FLOAT_LIT",
            ],
        )

    def test_line_comment(self):
        src = "int x; // comment\nx = 1;"
        toks, errs = tokenize(src)
        self.assertEqual(errs, [])
        self.assertEqual([t.type for t in toks][:4], ["INT", "IDENTIFIER", "SEMI", "IDENTIFIER"])

    def test_block_comment(self):
        src = "int /* ok */ y;"
        toks, errs = tokenize(src)
        self.assertEqual(errs, [])
        self.assertEqual([t.type for t in toks], ["INT", "IDENTIFIER", "SEMI"])

    def test_illegal_character(self):
        src = "int a @ b;"
        toks, errs = tokenize(src)
        self.assertTrue(len(errs) >= 1)
        self.assertIn("Illegal", errs[0]["message"])
        types = [t.type for t in toks]
        self.assertIn("INT", types)
        self.assertIn("IDENTIFIER", types)

    def test_unterminated_block_comment(self):
        src = "/* never ends"
        toks, errs = tokenize(src)
        self.assertTrue(any("Unterminated" in e["message"] for e in errs))

    def test_format_token_stream(self):
        src = "int x;"
        toks, errs = tokenize(src)
        self.assertEqual(errs, [])
        s = format_token_stream(toks)
        self.assertIn("INT", s)
        self.assertIn("x", s)


if __name__ == "__main__":
    unittest.main()
