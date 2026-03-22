"""
Constant-expression helpers for basic static checks (STEP 4).

If evaluation fails, the expression is treated as non-constant (unknown).
"""

from __future__ import annotations

from typing import Optional

from parser.ast import BinaryOp, Expr, Literal, UnaryOp


def try_const_eval(expr: Expr) -> Optional[float]:
    """
    Evaluate a compile-time constant numeric expression, if possible.
    Returns a float value; None if not constant.
    """
    if isinstance(expr, Literal):
        try:
            return float(expr.value)
        except ValueError:
            return None

    if isinstance(expr, UnaryOp):
        if expr.op == "!":
            v = try_const_eval(expr.operand)
            if v is None:
                return None
            # C semantics: !x is 1 if x==0 else 0
            return 1.0 if v == 0.0 else 0.0
        if expr.op == "-":
            v = try_const_eval(expr.operand)
            if v is None:
                return None
            return -v
        return None

    if isinstance(expr, BinaryOp):
        a = try_const_eval(expr.left)
        b = try_const_eval(expr.right)
        if a is None or b is None:
            return None
        op = expr.op
        if op == "+":
            return a + b
        if op == "-":
            return a - b
        if op == "*":
            return a * b
        if op == "/":
            if b == 0.0:
                return None
            return a / b
        if op == "%":
            if int(b) == 0:
                return None
            return float(int(a) % int(b))
        if op == "&&":
            return 1.0 if (a != 0.0 and b != 0.0) else 0.0
        if op == "||":
            return 1.0 if (a != 0.0 or b != 0.0) else 0.0
        if op == "==":
            return 1.0 if a == b else 0.0
        if op == "!=":
            return 1.0 if a != b else 0.0
        if op == "<":
            return 1.0 if a < b else 0.0
        if op == ">":
            return 1.0 if a > b else 0.0
        if op == "<=":
            return 1.0 if a <= b else 0.0
        if op == ">=":
            return 1.0 if a >= b else 0.0

    return None


def condition_is_constant_truthy(expr: Expr) -> bool:
    """True if the expression is constant and non-zero (C while-condition)."""
    v = try_const_eval(expr)
    return v is not None and v != 0.0


def condition_is_constant_false(expr: Expr) -> bool:
    """True if the expression is constant and zero."""
    v = try_const_eval(expr)
    return v is not None and v == 0.0
