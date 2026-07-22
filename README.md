# AI-Powered Code Analysis Assistant (CLI)

> **Academic stage:** **4th year** AI + SE · **Created:** January 2026  
> **Learning focus:** Static analysis · TreeSitter ASTs · code smells · CodeBERT embeddings · LangChain-style orchestration · safe-by-design tooling (no code execution)

## About

CLI pipeline: **AST → smells → similarity → refactor hints**.  
Product UI successor: **[RefactorAI](https://github.com/Sankalp774/AI-Code-Refactor-and-Optimization)**.

## What I learned

| Topic | How this project taught it |
|-------|----------------------------|
| Program analysis | TreeSitter AST parsing |
| Code quality | Anti-pattern detection |
| Code embeddings | CodeBERT similarity |
| Pipeline design | Orchestrated multi-stage analysis |
| Security mindset | Static-only, never execute user code |
| Reporting | JSON export for CI-style use |

## Quickstart

```bash
pip install -r requirements.txt
python main.py analyze example_code.py
python export_report.py example_code.py -o metrics/report.json
pytest tests/ -q
```

## Author

Sankalp Sahu
