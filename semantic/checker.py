"""
Semantic analysis: symbol table, duplicate/undeclared names, type checking.
"""

from __future__ import annotations

from typing import List, Optional, Tuple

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
from semantic.symbol_table import Scope

TypeName = str  # "int" | "float"


def _line(node: object) -> int:
    ln = getattr(node, "lineno", None)
    return int(ln) if ln is not None else 0


def _err(
    line: int,
    category: str,
    message: str,
    column: int = 0,
) -> dict:
    return {
        "line": line,
        "column": column,
        "type": "semantic",
        "category": category,
        "message": message,
    }


def analyze(program: Program) -> List[dict]:
    """Run semantic checks on a Program. Returns a list of error dicts."""
    errors: List[dict] = []
    scope = Scope(parent=None)
    for stmt in program.statements:
        _analyze_stmt(stmt, scope, errors)
    return errors


def _analyze_stmt(stmt: Stmt, scope: Scope, errors: List[dict]) -> None:
    if isinstance(stmt, EmptyStmt):
        return
    if isinstance(stmt, DeclStmt):
        _check_decl(stmt, scope, errors)
        return
    if isinstance(stmt, AssignStmt):
        _check_assign(stmt, scope, errors)
        return
    if isinstance(stmt, IfStmt):
        _check_condition(stmt.condition, scope, errors, context="if")
        _analyze_stmt(stmt.then_stmt, scope, errors)
        if stmt.else_stmt is not None:
            _analyze_stmt(stmt.else_stmt, scope, errors)
        return
    if isinstance(stmt, WhileStmt):
        _check_condition(stmt.condition, scope, errors, context="while")
        _analyze_stmt(stmt.body, scope, errors)
        return
    if isinstance(stmt, BlockStmt):
        inner = Scope(parent=scope)
        for s in stmt.statements:
            _analyze_stmt(s, inner, errors)
        return


def _check_decl(stmt: DeclStmt, scope: Scope, errors: List[dict]) -> None:
    line = _line(stmt)
    if not scope.define(stmt.name, stmt.type_name):
        errors.append(
            _err(
                line,
                "duplicate",
                f"Duplicate declaration of '{stmt.name}' in the same scope",
            )
        )
        return
    if stmt.init is not None:
        t, _ = _infer_expr(stmt.init, scope, errors)
        if t is None:
            return
        if not _assign_compatible(stmt.type_name, t):
            errors.append(
                _err(
                    line,
                    "type",
                    f"Type mismatch in initializer: cannot assign {t} to {stmt.type_name}",
                )
            )


def _check_assign(stmt: AssignStmt, scope: Scope, errors: List[dict]) -> None:
    line = _line(stmt)
    lhs = scope.lookup(stmt.name)
    if lhs is None:
        errors.append(
            _err(line, "undeclared", f"Use of undeclared variable '{stmt.name}'")
        )
        return
    rt, _ = _infer_expr(stmt.value, scope, errors)
    if rt is None:
        return
    if not _assign_compatible(lhs, rt):
        errors.append(
            _err(
                line,
                "type",
                f"Type mismatch in assignment to '{stmt.name}': {lhs} cannot be assigned from {rt}",
            )
        )


def _check_condition(expr: Expr, scope: Scope, errors: List[dict], context: str) -> None:
    t, _ = _infer_expr(expr, scope, errors)
    if t is None:
        return
    if t not in ("int", "float"):
        errors.append(
            _err(
                _line(expr),
                "type",
                f"Invalid type for {context} condition",
            )
        )


def _assign_compatible(lhs: TypeName, rhs: TypeName) -> bool:
    if lhs == rhs:
        return True
    # Widening: float <- int
    if lhs == "float" and rhs == "int":
        return True
    return False


def _infer_expr(
    expr: Expr, scope: Scope, errors: List[dict]
) -> Tuple[Optional[TypeName], Optional[Expr]]:
    if isinstance(expr, Literal):
        return expr.kind, expr
    if isinstance(expr, Identifier):
        t = scope.lookup(expr.name)
        if t is None:
            errors.append(
                _err(
                    _line(expr),
                    "undeclared",
                    f"Use of undeclared variable '{expr.name}'",
                )
            )
            return None, expr
        return t, expr
    if isinstance(expr, UnaryOp):
        return _infer_unary(expr, scope, errors)
    if isinstance(expr, BinaryOp):
        return _infer_binary(expr, scope, errors)
    return None, expr


def _infer_unary(
    expr: UnaryOp, scope: Scope, errors: List[dict]
) -> Tuple[Optional[TypeName], UnaryOp]:
    t, _ = _infer_expr(expr.operand, scope, errors)
    if t is None:
        return None, expr
    if expr.op == "!":
        return "int", expr
    if expr.op == "-":
        if t not in ("int", "float"):
            errors.append(
                _err(_line(expr), "type", "Unary '-' requires numeric operand")
            )
            return None, expr
        return t, expr
    errors.append(_err(_line(expr), "type", f"Unknown unary operator {expr.op!r}"))
    return None, expr


def _infer_binary(
    expr: BinaryOp, scope: Scope, errors: List[dict]
) -> Tuple[Optional[TypeName], BinaryOp]:
    op = expr.op
    lt, _ = _infer_expr(expr.left, scope, errors)
    rt, _ = _infer_expr(expr.right, scope, errors)
    if lt is None or rt is None:
        return None, expr

    if op in ("&&", "||"):
        if lt not in ("int", "float") or rt not in ("int", "float"):
            errors.append(
                _err(_line(expr), "type", f"Operands of {op} must be numeric")
            )
            return None, expr
        return "int", expr

    if op in ("==", "!=", "<", ">", "<=", ">="):
        if lt not in ("int", "float") or rt not in ("int", "float"):
            errors.append(
                _err(_line(expr), "type", f"Operands of {op} must be numeric")
            )
            return None, expr
        return "int", expr

    if op == "%":
        if lt != "int" or rt != "int":
            errors.append(
                _err(
                    _line(expr),
                    "type",
                    "Operator % requires both operands to be int",
                )
            )
            return None, expr
        return "int", expr

    if op in ("+", "-", "*", "/"):
        if lt not in ("int", "float") or rt not in ("int", "float"):
            errors.append(
                _err(_line(expr), "type", f"Operands of {op} must be numeric")
            )
            return None, expr
        if lt == "float" or rt == "float":
            return "float", expr
        return "int", expr

    errors.append(_err(_line(expr), "type", f"Unknown binary operator {op!r}"))
    return None, expr
