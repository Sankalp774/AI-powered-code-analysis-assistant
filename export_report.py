"""Export a structured analysis report for a file.

Usage:
  python export_report.py path/to/file.py -o metrics/report.json
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from src.orchestrator import AnalysisOrchestrator
from src.report import build_report, write_report


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("path")
    p.add_argument("-o", "--output", default="metrics/report.json")
    args = p.parse_args()
    orch = AnalysisOrchestrator()
    target = Path(args.path)
    if target.is_file():
        analysis = orch.analyze_file(target)
    else:
        analysis = orch.analyze_directory(target) if hasattr(orch, "analyze_directory") else orch.analyze_file(target)
    report = build_report(str(target), analysis, extra={"tool": "AI-powered-code-analysis-assistant"})
    out = write_report(report, args.output)
    print(f"Wrote {out}")
    print(json.dumps({"target": report["target"], "keys": list(analysis.keys()) if isinstance(analysis, dict) else type(analysis).__name__}, indent=2))


if __name__ == "__main__":
    main()
