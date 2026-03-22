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

## Upload to GitHub

1. Install [Git for Windows](https://git-scm.com/download/win) (or use GitHub Desktop).

2. Create a **new empty repository** on [GitHub](https://github.com/new) (no README/license if you will push existing files).

3. In a terminal, from **this folder** (`static-analyzer`):

```bash
git init
git add .
git commit -m "Initial commit: static analyzer (PLY lexer/parser, semantic, static, Flask UI)"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
git push -u origin main
```

Replace `YOUR_USERNAME` and `YOUR_REPO_NAME` with your GitHub user and repository name.

**SSH** (if you use SSH keys):

```bash
git remote add origin git@github.com:YOUR_USERNAME/YOUR_REPO_NAME.git
git push -u origin main
```

If GitHub shows a default branch name other than `main`, match it or rename in the repo settings.

## License

Add a `LICENSE` file in the repository if you need one.
