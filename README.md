# Static Code Analyzer

A **simplified C-like** static analyzer in **Python** using **PLY** (lex + yacc): lexical analysis, parsing, semantic checks (symbol table, types), and static checks (unused variables, unreachable code, infinite-loop heuristic). Optional **Flask** web UI.

## Requirements

- Python 3.10+
- Dependencies: `pip install -r requirements.txt`

## Usage

**CLI** (from this directory):

```bash
python main.py path/to/source.c
python main.py -   # stdin
```

**Web UI**:

```bash
python webapp.py
```

Open http://127.0.0.1:5000

**Tests**:

```bash
python -m unittest discover -s tests -v
```

## Project layout

| Path | Role |
|------|------|
| `lexer/` | Tokenizer (PLY lex) |
| `parser/` | Parser + AST (PLY yacc) |
| `semantic/` | Symbol table & type checking |
| `analyzer/` | Unused vars, unreachable code, loop heuristic |
| `reporter/` | Normalized issues & report text |
| `pipeline.py` | Full pipeline |
| `main.py` | CLI entry |
| `webapp.py` | Flask UI |

