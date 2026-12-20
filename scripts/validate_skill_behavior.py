#!/usr/bin/env python3
"""Cross-check documented skill behavior against Sculta implementation contracts."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTRACTS = ROOT / "skill-evals" / "behavior-cases.json"


def read(relative: str) -> str:
    path = ROOT / relative
    if not path.is_file():
        raise FileNotFoundError(f"required contract file is missing: {relative}")
    return path.read_text(encoding="utf-8")


def main() -> int:
    data = json.loads(CONTRACTS.read_text(encoding="utf-8"))
    if data.get("schema") != "sculta.skill-behavior-contracts/1":
        raise SystemExit("unsupported behavior-contract schema")
    failures = []
    for case in data.get("cases", []):
        case_id = case.get("id", "<unnamed>")
        for key, forbidden in (("source", "forbidden_source"), ("skill", "forbidden_skill"), ("test", "forbidden_test")):
            if key in case:
                text = read(case[key])
                for needle in case.get(forbidden, []):
                    if needle in text:
                        failures.append(f"{case_id}: forbidden text in {case[key]}: {needle}")
        for key, required in (("source", "required_source"), ("skill", "required_skill"), ("test", "required_test")):
            if key in case:
                text = read(case[key])
                for needle in case.get(required, []):
                    if needle not in text:
                        failures.append(f"{case_id}: missing required text in {case[key]}: {needle}")
        for key in ("source", "skill", "test"):
            if key in case and f"ordered_{key}" in case:
                text = read(case[key])
                positions = [text.find(needle) for needle in case[f"ordered_{key}"]]
                if any(position < 0 for position in positions) or positions != sorted(positions):
                    failures.append(f"{case_id}: required execution order not present in {case[key]}: {case[f'ordered_{key}']}")
    print(json.dumps({"ok": not failures, "cases": len(data.get("cases", [])), "failures": failures}, indent=2))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
