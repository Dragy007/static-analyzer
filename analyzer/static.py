"""
Static analysis: unused variables, unreachable code, infinite-loop heuristic.
"""

from __future__ import annotations

from typing import List

from parser.ast import (
    AssignStmt,
    BinaryOp,
    BlockStmt,
    DeclStmt,
    EmptyStmt,
    Expr,
    Identifier,
    IfStmt,
    Literal,
    Program,
    Stmt,
    UnaryOp,
    WhileStmt,
)
from analyzer.constants import condition_is_constant_truthy
from analyzer.usage import UsageScope


def _static_err(
    line: int,
    category: str,
    message: str,
    column: int = 0,
) -> dict:
    return {
        "line": line,
        "column": column,
        "type": "static",
        "category": category,
        "message": message,
    }


def _line(node: object) -> int:
    ln = getattr(node, "lineno", None)
    return int(ln) if ln is not None else 0


def analyze(program: Program) -> List[dict]:
    """
    Run static checks on a Program (best after successful parse + semantic pass).

    Categories:
      - unused_variable: declared but never read
      - unreachable: statement cannot execute (sequential control flow)
      - infinite_loop: while condition is constantly non-zero (no break in language)
    """
    errors: List[dict] = []
    scope = UsageScope(parent=None)
    _analyze_statement_list(program.statements, scope, errors)
    for name, ln in scope.unused_decls():
        errors.append(
            _static_err(
                ln,
                "unused_variable",
                f"Variable '{name}' is never read",
            )
        )
    return errors


def _analyze_statement_list(stmts: List[Stmt], scope: UsageScope, errors: List[dict]) -> None:
    i = 0
    while i < len(stmts):
        stmt = stmts[i]
        _analyze_stmt(stmt, scope, errors)

        if isinstance(stmt, WhileStmt) and condition_is_constant_truthy(stmt.condition):
            errors.append(
                _static_err(
                    _line(stmt),
                    "infinite_loop",
                    "While condition is constantly true; loop does not terminate (no break in language)",
                )
            )
            for j in range(i + 1, len(stmts)):
                _report_unreachable(stmts[j], scope, errors)
            break

        i += 1


def _report_unreachable(stmt: Stmt, scope: UsageScope, errors: List[dict]) -> None:
    """Mark a statement as unreachable (sequential after non-terminating loop)."""
    errors.append(
        _static_err(
            _line(stmt) or 1,
            "unreachable",
            "Unreachable statement (previous loop never exits)",
        )
    )
    _analyze_stmt(stmt, scope, errors)


def _analyze_stmt(stmt: Stmt, scope: UsageScope, errors: List[dict]) -> None:
    if isinstance(stmt, EmptyStmt):
        return
    if isinstance(stmt, DeclStmt):
        scope.declare(stmt.name, _line(stmt) or 1)
        if stmt.init is not None:
            _walk_expr_reads(stmt.init, scope)
        return
    if isinstance(stmt, AssignStmt):
        _walk_expr_reads(stmt.value, scope)
        return
    if isinstance(stmt, IfStmt):
        _walk_expr_reads(stmt.condition, scope)
        _analyze_stmt(stmt.then_stmt, scope, errors)
        if stmt.else_stmt is not None:
            _analyze_stmt(stmt.else_stmt, scope, errors)
        return
    if isinstance(stmt, WhileStmt):
        _walk_expr_reads(stmt.condition, scope)
        inner = UsageScope(parent=scope)
        _analyze_while_body(stmt.body, inner, errors)
        return
    if isinstance(stmt, BlockStmt):
        inner = UsageScope(parent=scope)
        _analyze_statement_list(stmt.statements, inner, errors)
        for name, ln in inner.unused_decls():
            errors.append(
                _static_err(
                    ln,
                    "unused_variable",
                    f"Variable '{name}' is never read",
                )
            )
        return


def _analyze_while_body(body: Stmt, scope: UsageScope, errors: List[dict]) -> None:
    """While body: single stmt or block — one scope for body decls."""
    if isinstance(body, BlockStmt):
        inner = UsageScope(parent=scope)
        _analyze_statement_list(body.statements, inner, errors)
        for name, ln in inner.unused_decls():
            errors.append(
                _static_err(
                    ln,
                    "unused_variable",
                    f"Variable '{name}' is never read",
                )
            )
    else:
        _analyze_stmt(body, scope, errors)
        for name, ln in scope.unused_decls():
            errors.append(
                _static_err(
                    ln,
                    "unused_variable",
                    f"Variable '{name}' is never read",
                )
            )


def _walk_expr_reads(expr: Expr, scope: UsageScope) -> None:
    if isinstance(expr, Identifier):
        scope.mark_read(expr.name)
        return
    if isinstance(expr, Literal):
        return
    if isinstance(expr, UnaryOp):
        _walk_expr_reads(expr.operand, scope)
        return
    if isinstance(expr, BinaryOp):
        _walk_expr_reads(expr.left, scope)
        _walk_expr_reads(expr.right, scope)
        return
