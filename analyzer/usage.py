"""
Track variable declarations and read uses for unused-variable detection.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple


@dataclass
class UsageScope:
    parent: Optional[UsageScope] = None
    # name -> (decl_line, was_read)
    defs: Dict[str, Tuple[int, bool]] = field(default_factory=dict)

    def declare(self, name: str, decl_line: int) -> None:
        self.defs[name] = (decl_line, False)

    def mark_read(self, name: str) -> None:
        s: Optional[UsageScope] = self
        while s is not None:
            if name in s.defs:
                ln, _ = s.defs[name]
                s.defs[name] = (ln, True)
                return
            s = s.parent

    def unused_decls(self) -> List[Tuple[str, int]]:
        out: List[Tuple[str, int]] = []
        for name, (ln, used) in self.defs.items():
            if not used:
                out.append((name, ln))
        return out
