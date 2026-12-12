# Implements: REQ-005
"""Spec-to-code-to-test traceability for specification-driven development."""
from __future__ import annotations

import re

REQ_ID = re.compile(r"\bREQ-\d{3}\b")


def trace(spec: str, tests: dict[str, str], code: dict[str, str]) -> dict:
    required = sorted(set(REQ_ID.findall(spec)))
    index: dict[str, dict[str, list[str]]] = {r: {"tests": [], "code": []} for r in required}
    for kind, blobs in (("tests", tests), ("code", code)):
        for path, content in blobs.items():
            for rid in set(REQ_ID.findall(content)):
                if rid in index:
                    index[rid][kind].append(path)
    uncovered = [r for r, v in index.items() if not v["tests"]]
    unimplemented = [r for r, v in index.items() if not v["code"]]
    return {"requirements": index, "untested": uncovered, "unimplemented": unimplemented,
            "coverage_pct": round(100 * (len(required) - len(uncovered)) / len(required), 1) if required else 100.0}