"""
PLY yacc parser: builds an AST from token stream (lexer must be built first).
"""

from __future__ import annotations

import sys
from typing import Any, List, Optional, Tuple


def _lineno(p: Any, i: int) -> Optional[int]:
    """Line number for grammar symbol i (1-based). Prefers linespan for non-terminals."""
    try:
        span = p.linespan(i)
        if span[0] is not None and int(span[0]) > 0:
            return int(span[0])
    except (IndexError, AttributeError, LookupError, TypeError, ValueError):
        pass
    try:
        v = int(p.lineno(i))
        return v if v > 0 else None
    except (IndexError, AttributeError, LookupError, TypeError, ValueError):
        return None

import ply.yacc as yacc

from lexer.lexer import _get_lexer, prepare_lexer, tokens  # noqa: F401 — tokens used by yacc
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

# PLY reads `tokens` from this module; re-export for yacc module=.
__all__ = ["parse", "syntax_errors", "format_ast"]

# yacc needs the tokens variable from lexer — already imported as `tokens`.

syntax_errors: List[dict] = []

# Operator precedence (low → high).
precedence = (
    ("left", "OR"),
    ("left", "AND"),
    ("nonassoc", "EQ", "NE", "LT", "GT", "LE", "GE"),
    ("left", "PLUS", "MINUS"),
    ("left", "MUL", "DIV", "MOD"),
    ("right", "NOT"),
    ("right", "UMINUS"),
)


def _reset_errors() -> None:
    syntax_errors.clear()


def p_program(p: Any) -> None:
    """program : statement_list"""
    p[0] = Program(statements=p[1])


def p_program_empty(p: Any) -> None:
    """program : empty"""
    p[0] = Program(statements=[])


def p_statement_list_many(p: Any) -> None:
    """statement_list : statement_list statement"""
    p[0] = p[1] + [p[2]]


def p_statement_list_one(p: Any) -> None:
    """statement_list : statement"""
    p[0] = [p[1]]


def p_statement_decl(p: Any) -> None:
    """statement : declaration"""
    p[0] = p[1]


def p_statement_assign(p: Any) -> None:
    """statement : assignment"""
    p[0] = p[1]


def p_statement_if(p: Any) -> None:
    """statement : if_stmt"""
    p[0] = p[1]


def p_statement_while(p: Any) -> None:
    """statement : while_stmt"""
    p[0] = p[1]


def p_statement_block(p: Any) -> None:
    """statement : block"""
    p[0] = p[1]


def p_statement_empty(p: Any) -> None:
    """statement : SEMI"""
    p[0] = EmptyStmt(lineno=_lineno(p, 1))


def p_declaration_no_init(p: Any) -> None:
    """declaration : type IDENTIFIER SEMI"""
    p[0] = DeclStmt(
        type_name=p[1], name=p[2], init=None, lineno=_lineno(p, 2)
    )


def p_declaration_init(p: Any) -> None:
    """declaration : type IDENTIFIER ASSIGN expr SEMI"""
    p[0] = DeclStmt(
        type_name=p[1], name=p[2], init=p[4], lineno=_lineno(p, 2)
    )


def p_type_int(p: Any) -> None:
    """type : INT"""
    p[0] = "int"


def p_type_float(p: Any) -> None:
    """type : FLOAT"""
    p[0] = "float"


def p_assignment(p: Any) -> None:
    """assignment : IDENTIFIER ASSIGN expr SEMI"""
    p[0] = AssignStmt(name=p[1], value=p[3], lineno=_lineno(p, 1))


def p_if_else(p: Any) -> None:
    """if_stmt : IF LPAREN expr RPAREN statement ELSE statement"""
    p[0] = IfStmt(
        condition=p[3], then_stmt=p[5], else_stmt=p[7], lineno=_lineno(p, 1)
    )


def p_if_no_else(p: Any) -> None:
    """if_stmt : IF LPAREN expr RPAREN statement"""
    p[0] = IfStmt(condition=p[3], then_stmt=p[5], else_stmt=None, lineno=_lineno(p, 1))


def p_while(p: Any) -> None:
    """while_stmt : WHILE LPAREN expr RPAREN statement"""
    p[0] = WhileStmt(condition=p[3], body=p[5], lineno=_lineno(p, 1))


def p_block_nonempty(p: Any) -> None:
    """block : LBRACE statement_list RBRACE"""
    p[0] = BlockStmt(statements=p[2], lineno=_lineno(p, 1))


def p_block_empty(p: Any) -> None:
    """block : LBRACE RBRACE"""
    p[0] = BlockStmt(statements=[], lineno=_lineno(p, 1))


def p_empty(p: Any) -> None:
    """empty :"""
    pass


# --- Expressions ------------------------------------------------------------------


def p_expr_bin(p: Any) -> None:
    """expr : expr OR expr
    | expr AND expr
    | expr EQ expr
    | expr NE expr
    | expr LT expr
    | expr GT expr
    | expr LE expr
    | expr GE expr
    | expr PLUS expr
    | expr MINUS expr
    | expr MUL expr
    | expr DIV expr
    | expr MOD expr
    """
    p[0] = BinaryOp(op=p[2], left=p[1], right=p[3], lineno=_lineno(p, 2))


def p_expr_group(p: Any) -> None:
    """expr : LPAREN expr RPAREN"""
    p[0] = p[2]


def p_expr_not(p: Any) -> None:
    """expr : NOT expr"""
    p[0] = UnaryOp(op="!", operand=p[2], lineno=_lineno(p, 1))


def p_expr_uminus(p: Any) -> None:
    """expr : MINUS expr %prec UMINUS"""
    p[0] = UnaryOp(op="-", operand=p[2], lineno=_lineno(p, 1))


def p_expr_identifier(p: Any) -> None:
    """expr : IDENTIFIER"""
    p[0] = Identifier(name=p[1], lineno=_lineno(p, 1))


def p_expr_int(p: Any) -> None:
    """expr : INT_LIT"""
    p[0] = Literal(kind="int", value=p[1], lineno=_lineno(p, 1))


def p_expr_float(p: Any) -> None:
    """expr : FLOAT_LIT"""
    p[0] = Literal(kind="float", value=p[1], lineno=_lineno(p, 1))


def p_error(p: Any) -> None:
    if p is None:
        syntax_errors.append(
            {
                "line": 0,
                "column": 0,
                "type": "syntax",
                "message": "Syntax error at end of input (unexpected EOF)",
            }
        )
        return
    col = p.lexpos - getattr(p.lexer, "line_start", 0) + 1
    syntax_errors.append(
        {
            "line": p.lineno,
            "column": col,
            "type": "syntax",
            "message": f"Syntax error near {p.type} ({repr(p.value)})",
        }
    )


_parser_singleton: Optional[Any] = None


def _get_parser() -> Any:
    global _parser_singleton
    if _parser_singleton is None:
        _parser_singleton = yacc.yacc(module=sys.modules[__name__], debug=0)
    return _parser_singleton


def parse(source: str) -> Tuple[Optional[Program], List[dict]]:
    """
    Parse source text into a Program AST.

    Returns (ast_or_none, syntax_errors). Lexical errors are not run here;
    use lexer.tokenize first if you need them.
    """
    _reset_errors()
    lexer = _get_lexer()
    prepare_lexer(lexer)
    lexer.input(source)
    parser = _get_parser()
    result = parser.parse(lexer=lexer)
    return result, list(syntax_errors)


def format_ast(node: Any, indent: int = 0) -> str:
    """Pretty-print AST for demos and tests."""
    pad = "  " * indent

    if node is None:
        return pad + "None\n"

    if isinstance(node, Program):
        lines = [f"{pad}Program\n"]
        for s in node.statements:
            lines.append(format_ast(s, indent + 1))
        return "".join(lines)

    if isinstance(node, DeclStmt):
        head = f"{pad}DeclStmt({node.type_name} {node.name})\n"
        if node.init is None:
            return head
        return head + format_ast(node.init, indent + 1)

    if isinstance(node, AssignStmt):
        return (
            f"{pad}AssignStmt({node.name})\n"
            + format_ast(node.value, indent + 1)
        )

    if isinstance(node, IfStmt):
        s = f"{pad}IfStmt\n" + format_ast(node.condition, indent + 1)
        s += format_ast(node.then_stmt, indent + 1)
        if node.else_stmt is not None:
            s += f"{pad}Else\n" + format_ast(node.else_stmt, indent + 1)
        return s

    if isinstance(node, WhileStmt):
        return (
            f"{pad}WhileStmt\n"
            + format_ast(node.condition, indent + 1)
            + format_ast(node.body, indent + 1)
        )

    if isinstance(node, BlockStmt):
        lines = [f"{pad}BlockStmt\n"]
        for st in node.statements:
            lines.append(format_ast(st, indent + 1))
        return "".join(lines)

    if isinstance(node, EmptyStmt):
        return f"{pad}EmptyStmt\n"

    if isinstance(node, Identifier):
        return f"{pad}Identifier({node.name})\n"

    if isinstance(node, Literal):
        return f"{pad}Literal({node.kind} {node.value})\n"

    if isinstance(node, BinaryOp):
        return (
            f"{pad}BinaryOp({node.op})\n"
            + format_ast(node.left, indent + 1)
            + format_ast(node.right, indent + 1)
        )

    if isinstance(node, UnaryOp):
        return f"{pad}UnaryOp({node.op})\n" + format_ast(node.operand, indent + 1)

    return f"{pad}{node!r}\n"
