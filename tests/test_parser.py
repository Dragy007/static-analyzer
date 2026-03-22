"""Tests for the yacc parser and AST."""

import unittest
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from parser.ast import AssignStmt, BinaryOp, BlockStmt, DeclStmt, Identifier, IfStmt, Literal, Program, WhileStmt
from parser.parser import format_ast, parse


class TestParser(unittest.TestCase):
    def test_decl_and_assign(self):
        src = "int x;\nx = 1 + 2 * 3;"
        ast, errs = parse(src)
        self.assertEqual(errs, [])
        assert ast is not None
        self.assertIsInstance(ast, Program)
        self.assertEqual(len(ast.statements), 2)
        self.assertIsInstance(ast.statements[0], DeclStmt)
        self.assertIsInstance(ast.statements[1], AssignStmt)
        a = ast.statements[1]
        assert isinstance(a, AssignStmt)
        self.assertIsInstance(a.value, BinaryOp)
        assert isinstance(a.value, BinaryOp)
        self.assertEqual(a.value.op, "+")

    def test_if_else_while_block(self):
        src = """
        int x;
        if (x > 0) {
          x = 1;
        } else {
          x = 2;
        }
        while (x < 10) {
          x = x + 1;
        }
        """
        ast, errs = parse(src)
        self.assertEqual(errs, [])
        assert ast is not None
        self.assertEqual(len(ast.statements), 3)
        self.assertIsInstance(ast.statements[1], IfStmt)
        self.assertIsInstance(ast.statements[2], WhileStmt)

    def test_empty_block_and_semi(self):
        src = "{} ;"
        ast, errs = parse(src)
        self.assertEqual(errs, [])
        assert ast is not None
        self.assertEqual(len(ast.statements), 2)

    def test_decl_with_init(self):
        src = "float y = 3.14;"
        ast, errs = parse(src)
        self.assertEqual(errs, [])
        assert ast is not None
        d = ast.statements[0]
        self.assertIsInstance(d, DeclStmt)
        assert isinstance(d, DeclStmt)
        assert d.init is not None
        self.assertEqual(d.init.kind, "float")
        self.assertEqual(d.init.value, "3.14")

    def test_syntax_error(self):
        src = "int x"  # missing SEMI
        ast, errs = parse(src)
        self.assertTrue(len(errs) >= 1)
        self.assertEqual(errs[0]["type"], "syntax")

    def test_format_ast(self):
        src = "int a;\na = b + 1;"
        ast, errs = parse(src)
        self.assertEqual(errs, [])
        s = format_ast(ast)
        self.assertIn("DeclStmt", s)
        self.assertIn("AssignStmt", s)
        self.assertIn("BinaryOp", s)


if __name__ == "__main__":
    unittest.main()
