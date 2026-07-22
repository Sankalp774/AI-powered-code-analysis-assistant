# AI-Powered Code Analysis Assistant (CLI)

Static analysis pipeline for Python: **AST → smells → CodeBERT similarity → refactor hints**, without executing user code.

> **Product UI successor:** [RefactorAI](https://github.com/Sankalp774/AI-Code-Refactor-and-Optimization)  
> This repo is the **CLI research core** — keep both: systems depth here, product polish there.

## Pipeline

```text
files → safe load → TreeSitter AST → pattern detector
                   → CodeBERT embeddings → similar blocks
                   → refactor engine → structured report (JSON)
```

## Quickstart

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python main.py analyze example_code.py
python export_report.py example_code.py -o metrics/report.json
pytest tests/ -q
```

## Engineering highlights

| Capability | Module |
|------------|--------|
| Safe loading | `src/file_loader.py` |
| AST | `src/ast_parser.py` |
| Smell detection | `src/pattern_detector.py` |
| Semantic similarity | `src/embeddings.py` |
| Suggestions | `src/refactor_engine.py` |
| Orchestration | `src/orchestrator.py` |
| JSON reports | `src/report.py`, `export_report.py` |

## Interview talking points

- Static-only design (security conscious)  
- Modular stages you can unit-test independently  
- Embeddings for duplication beyond pure AST  
- Explicit JSON schema for CI integration  

## Limitations

- Python-first  
- CodeBERT download is heavy  
- Suggestions need human review  
- Prefer RefactorAI when demonstrating UX / LLM refactor loops  

## Author

Sankalp Sahu
