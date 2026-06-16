from __future__ import annotations

import argparse
import json
from pathlib import Path

from .audit import audit_plan
from .report import render_text


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit OpenClaw-style deployment plans.")
    parser.add_argument("command", choices=["audit"])
    parser.add_argument("path", type=Path)
    parser.add_argument("--format", choices=["text", "json"], default="text")
    args = parser.parse_args(argv)
    report = audit_plan(json.loads(args.path.read_text(encoding="utf-8")))
    print(json.dumps(report.to_dict(), indent=2) if args.format == "json" else render_text(report))
    return 0 if report.score >= 70 else 1


if __name__ == "__main__":
    raise SystemExit(main())
