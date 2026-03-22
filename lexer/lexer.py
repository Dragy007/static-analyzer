"""
PLY-based lexical analyzer for a simplified C-like language.

Produces a token stream and collects lexical errors (illegal characters).
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from typing import Any, List, Tuple

import ply.lex as lex

# --- Reserved words → token types -------------------------------------------------

_RESERVED = {
    "if": "IF",
    "else": "ELSE",
    "while": "WHILE",
    "int": "INT",
    "float": "FLOAT",
    "return": "RETURN",
    "void": "VOID",
}

# --- Token list (PLY requires this name) ----------------------------------------

tokens: Tuple[str, ...] = (
    "IDENTIFIER",
    "INT_LIT",
    "FLOAT_LIT",
    "EQ",
    "NE",
    "LE",
    "GE",
    "AND",
    "OR",
    "ASSIGN",
    "PLUS",
    "MINUS",
    "MUL",
    "DIV",
    "MOD",
    "LT",
    "GT",
    "NOT",
    "SEMI",
    "COMMA",
    "LPAREN",
    "RPAREN",
    "LBRACE",
    "RBRACE",
) + tuple(_RESERVED.values())

# Exclusive state for /* ... */ so unterminated blocks are detectable at EOF.
states: Tuple[Tuple[str, str], ...] = (("comment", "exclusive"),)

# Whitespace (not newline — we count lines in t_newline).
t_ignore = " \t\r"

# --- Comments -------------------------------------------------------------------


def t_begin_comment(t: Any) -> None:
    r"/\*"
    t.lexer.begin("comment")


t_comment_ignore = " \t"


def t_comment_end(t: Any) -> None:
    r"\*/"
    t.lexer.begin("INITIAL")


def t_comment_newline(t: Any) -> None:
    r"\n+"
    t.lexer.lineno += len(t.value)
    t.lexer.line_start = t.lexpos + len(t.value)


def t_comment_text(t: Any) -> None:
    r"[^*\n]+"


def t_comment_star(t: Any) -> None:
    r"\*"


def t_comment_error(t: Any) -> None:
    col = t.lexpos - getattr(t.lexer, "line_start", 0) + 1
    t.lexer.errors.append(
        {
            "line": t.lexer.lineno,
            "column": col,
            "type": "lexical",
            "message": f"Illegal character in block comment: {repr(t.value[0])}",
        }
    )
    t.lexer.skip(1)


# --- Line comments (must come before DIV) ---------------------------------------


def t_COMMENT_LINE(t: Any) -> None:
    r"//.*"


# --- Multi-char operators (before single-char) ----------------------------------


def t_EQ(t: Any) -> Any:
    r"=="
    return t


def t_NE(t: Any) -> Any:
    r"!="
    return t


def t_LE(t: Any) -> Any:
    r"<="
    return t


def t_GE(t: Any) -> Any:
    r">="
    return t


def t_AND(t: Any) -> Any:
    r"&&"
    return t


def t_OR(t: Any) -> Any:
    r"\|\|"
    return t


# --- Literals (float before int so `123.45` is one token) ------------------------


def t_FLOAT_LIT(t: Any) -> Any:
    r"(\d+\.\d*|\d*\.\d+)([eE][+-]?\d+)?|\d+[eE][+-]?\d+"
    return t


def t_INT_LIT(t: Any) -> Any:
    r"\d+"
    return t


# --- Identifiers / keywords -----------------------------------------------------


def t_IDENTIFIER(t: Any) -> Any:
    r"[a-zA-Z_][a-zA-Z0-9_]*"
    t.type = _RESERVED.get(t.value, "IDENTIFIER")
    return t


# --- Single-char operators and punctuation --------------------------------------


def t_ASSIGN(t: Any) -> Any:
    r"="
    return t


def t_PLUS(t: Any) -> Any:
    r"\+"
    return t


def t_MINUS(t: Any) -> Any:
    r"-"
    return t


def t_MUL(t: Any) -> Any:
    r"\*"
    return t


def t_DIV(t: Any) -> Any:
    r"/"
    return t


def t_MOD(t: Any) -> Any:
    r"%"
    return t


def t_LT(t: Any) -> Any:
    r"<"
    return t


def t_GT(t: Any) -> Any:
    r">"
    return t


def t_NOT(t: Any) -> Any:
    r"!"
    return t


def t_SEMI(t: Any) -> Any:
    r";"
    return t


def t_COMMA(t: Any) -> Any:
    r","
    return t


def t_LPAREN(t: Any) -> Any:
    r"\("
    return t


def t_RPAREN(t: Any) -> Any:
    r"\)"
    return t


def t_LBRACE(t: Any) -> Any:
    r"\{"
    return t


def t_RBRACE(t: Any) -> Any:
    r"\}"
    return t


# --- Newlines -------------------------------------------------------------------


def t_newline(t: Any) -> None:
    r"\n+"
    t.lexer.lineno += len(t.value)
    t.lexer.line_start = t.lexpos + len(t.value)


def t_error(t: Any) -> None:
    col = t.lexpos - getattr(t.lexer, "line_start", 0) + 1
    t.lexer.errors.append(
        {
            "line": t.lexer.lineno,
            "column": col,
            "type": "lexical",
            "message": f"Illegal character {repr(t.value[0])}",
        }
    )
    t.lexer.skip(1)


# --- Public API -----------------------------------------------------------------

_lexer_singleton: Any = None


def _get_lexer() -> Any:
    global _lexer_singleton
    if _lexer_singleton is None:
        _lexer_singleton = lex.lex(module=sys.modules[__name__], debug=0)
    return _lexer_singleton


@dataclass(frozen=True)
class Token:
    """One lexical token with 1-based line and column."""

    type: str
    value: str
    line: int
    column: int


def prepare_lexer(lexer: Any) -> None:
    """Reset shared lexer state before a new `input()` (lexstate, line, errors)."""
    lexer.begin("INITIAL")
    lexer.lineno = 1
    lexer.line_start = 0
    lexer.errors = []


def tokenize(source: str) -> Tuple[List[Token], List[dict]]:
    """
    Tokenize `source`. Returns (tokens, lexical_errors).

    Lexical errors are dicts: line, column, type ('lexical'), message.
    """
    lexer = _get_lexer()
    prepare_lexer(lexer)
    lexer.input(source)

    out: List[Token] = []
    while True:
        tok = lexer.token()
        if tok is None:
            break
        col = tok.lexpos - lexer.line_start + 1
        out.append(Token(tok.type, tok.value, tok.lineno, col))

    errs = list(lexer.errors)
    if lexer.lexstate != "INITIAL":
        errs.append(
            {
                "line": lexer.lineno,
                "column": 1,
                "type": "lexical",
                "message": "Unterminated block comment (reached end of file inside /* */)",
            }
        )
    return out, errs


def format_token_stream(tokens: List[Token]) -> str:
    """Human-readable token stream for demos and tests."""
    lines = []
    for t in tokens:
        lines.append(f"{t.line:4d}:{t.column:<3d}  {t.type:12s}  {t.value!r}")
    return "\n".join(lines)
