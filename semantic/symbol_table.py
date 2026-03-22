"""
Scoped symbol table: name → type ("int" | "float").
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Optional


@dataclass
class Scope:
    """One lexical scope; inner scopes may shadow outer names."""

    parent: Optional[Scope] = None
    symbols: Dict[str, str] = field(default_factory=dict)

    def define(self, name: str, typ: str) -> bool:
        """
        Insert a symbol in this scope only.
        Returns False if `name` is already declared in this scope.
        """
        if name in self.symbols:
            return False
        self.symbols[name] = typ
        return True

    def lookup(self, name: str) -> Optional[str]:
        """Resolve `name` in this scope or any ancestor."""
        if name in self.symbols:
            return self.symbols[name]
        if self.parent is not None:
            return self.parent.lookup(name)
        return None
