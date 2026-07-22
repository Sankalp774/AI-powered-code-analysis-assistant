# AI-Powered Code Analysis Assistant (CLI)

Static **code analysis CLI** that finds smells, similar code blocks, and refactor suggestions **without executing** user code.

> **Related project:** For the full product UI (Monaco editor, Docker, local/cloud LLMs), see  
> **[RefactorAI — AI-Code-Refactor-and-Optimization](https://github.com/Sankalp774/AI-Code-Refactor-and-Optimization)**  
> This repo is the earlier **CLI / research prototype** (TreeSitter + CodeBERT + LangChain).

## Features

- **Safe static analysis only** — no compile/execute of user code  
- **AST parsing** via TreeSitter (Python)  
- **Anti-pattern detection** — long functions, deep nesting, magic numbers, etc.  
- **Similarity / duplication hints** via CodeBERT embeddings  
- **Refactor suggestions** with structured output  
- **Optional GitHub repo scan** (read-only API)

## Stack

| Component | Library |
|-----------|---------|
| AST | tree-sitter, tree-sitter-python |
| Embeddings | Transformers + CodeBERT |
| Orchestration | LangChain |
| GitHub | PyGithub |
| CLI | argparse + colorama |

## Layout

```text
main.py                 # CLI entry
src/
  file_loader.py
  ast_parser.py
  pattern_detector.py
  embeddings.py
  refactor_engine.py
  github_analyzer.py
  orchestrator.py
tests/
example_code.py         # sample input for local demos
requirements.txt
```

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Optional GitHub token (private/higher rate limits):

```bash
cp .env.example .env   # if present
# GITHUB_TOKEN=ghp_...
```

## Usage

```bash
# Analyze a file or directory
python main.py analyze path/to/file.py
python main.py analyze path/to/directory/

# Explain a file
python main.py explain path/to/file.py

# Analyze a public GitHub repo (rate-limited without token)
python main.py github owner/repo
```

Try the included sample:

```bash
python main.py analyze example_code.py
```

## Tests

```bash
pytest tests/ -v
```

## What I built

- Modular analysis pipeline (load → parse → detect → embed → suggest)  
- Safety-first design (static only)  
- CLI suitable for CI experiments  

## Limitations

- Python-first TreeSitter grammar in practice  
- CodeBERT downloads are large; first run is slow  
- Suggestions are assistive, not always correct — review before applying  
- Superseded as a **product** by RefactorAI; kept for architecture/CLI portfolio depth  

## License

Use freely for portfolio and learning. Add an MIT LICENSE if redistributing.
