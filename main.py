"""
Static Code Analyzer — run full pipeline on a source file.

Usage:
  python main.py <file>
  python main.py -   (read stdin)

Exit code: 0 if no issues, 1 if any diagnostic was reported, 2 on I/O errors.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from pipeline import analyze_file, analyze_source, has_issues
from reporter.report import print_report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Static analyzer for a simplified C-like language.",
    )
    parser.add_argument(
        "path",
        nargs="?",
        default="-",
        help="Source file path, or '-' for stdin (default: -)",
    )
    args = parser.parse_args(argv)

    try:
        if args.path == "-":
            source = sys.stdin.read()
            issues = analyze_source(source)
            hint = "<stdin>"
        else:
            p = Path(args.path)
            if not p.is_file():
                print(f"Error: not a file: {p}", file=sys.stderr)
                return 2
            issues = analyze_file(p)
            hint = str(p)
    except OSError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 2

    print_report(issues, source_hint=hint)
    return 1 if has_issues(issues) else 0


if __name__ == "__main__":
    raise SystemExit(main())
