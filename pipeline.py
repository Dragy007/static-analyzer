"""
End-to-end analysis pipeline: lex → parse → semantic → static → normalized issues.
"""

from __future__ import annotations

from pathlib import Path
from typing import List, Union

from analyzer.static import analyze as static_analyze
from lexer.lexer import tokenize
from parser.parser import parse
from reporter.issue import Issue
from reporter.report import collect_issues, sort_issues
from semantic.checker import analyze as semantic_analyze


def analyze_source(source: str) -> List[Issue]:
    """
    Run all phases on source text. Returns sorted Issue list (lexical through static).

    Parse/semantic/static run even if lexical errors exist. Semantic and static run only
    when parsing produces an AST.
    """
    _, lex_errs = tokenize(source)
    ast, syn_errs = parse(source)
    sem_errs = semantic_analyze(ast) if ast is not None else []
    st_errs = static_analyze(ast) if ast is not None else []
    merged = collect_issues(
        lexical=lex_errs,
        syntax=syn_errs,
        semantic=sem_errs,
        static=st_errs,
    )
    return sort_issues(merged)


def analyze_file(path: Union[str, Path]) -> List[Issue]:
    """Read UTF-8 file and run analyze_source."""
    p = Path(path)
    source = p.read_text(encoding="utf-8")
    return analyze_source(source)


def has_issues(issues: List[Issue]) -> bool:
    return len(issues) > 0
