"""
Abstract syntax tree for the simplified C-like language (STEP 2).
Optional lineno is set by the parser for diagnostics (STEP 3+).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional, Union

# --- Expressions ------------------------------------------------------------------


@dataclass
class Identifier:
    name: str
    lineno: Optional[int] = None


@dataclass
class Literal:
    """Numeric literal; value kept as string (lexer form)."""

    kind: str  # "int" | "float"
    value: str
    lineno: Optional[int] = None


@dataclass
class BinaryOp:
    op: str
    left: "Expr"
    right: "Expr"
    lineno: Optional[int] = None


@dataclass
class UnaryOp:
    op: str
    operand: "Expr"
    lineno: Optional[int] = None


Expr = Union[Identifier, Literal, BinaryOp, UnaryOp]

# --- Statements -------------------------------------------------------------------


@dataclass
class DeclStmt:
    type_name: str  # "int" | "float"
    name: str
    init: Optional[Expr] = None
    lineno: Optional[int] = None


@dataclass
class AssignStmt:
    name: str
    value: Expr
    lineno: Optional[int] = None


@dataclass
class IfStmt:
    condition: Expr
    then_stmt: "Stmt"
    else_stmt: Optional["Stmt"] = None
    lineno: Optional[int] = None


@dataclass
class WhileStmt:
    condition: Expr
    body: "Stmt"
    lineno: Optional[int] = None


@dataclass
class BlockStmt:
    statements: List["Stmt"] = field(default_factory=list)
    lineno: Optional[int] = None


@dataclass
class EmptyStmt:
    lineno: Optional[int] = None


Stmt = Union[DeclStmt, AssignStmt, IfStmt, WhileStmt, BlockStmt, EmptyStmt]


@dataclass
class Program:
    statements: List[Stmt] = field(default_factory=list)
