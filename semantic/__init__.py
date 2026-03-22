"""Semantic analysis — symbol table and type checking."""

from semantic.checker import analyze
from semantic.symbol_table import Scope

__all__ = ["analyze", "Scope"]
