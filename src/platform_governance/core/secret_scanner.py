# Implements: REQ-002, REQ-008
"""Gitleaks-style shift-left secret detection (regex rules + entropy, redacted output)."""
from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass

from .references import is_secret_reference

RULES: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("aws-access-key-id", re.compile(r"\b(AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("private-key-block", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----")),
    ("gitlab-pat", re.compile(r"\bglpat-[0-9A-Za-z_\-]{20,}\b")),
    ("generic-credential", re.compile(
        r"(?i)(password|passwd|secret|token|api[_-]?key)[\w.-]{0,64}\s*[:=]\s*['\"]?([^\s'\"#]{8,})")),
)
PLACEHOLDERS: tuple[str, ...] = ("changeme", "change-me", "example", "placeholder", "password", "xxxxxxxx")


@dataclass(frozen=True, slots=True)
class Finding:
    rule: str
    path: str
    line: int
    redacted: str


def _entropy(s: str) -> float:
    if not s:
        return 0.0
    length = len(s)
    return -sum((count / length) * math.log2(count / length) for count in Counter(s).values())


def _redact(s: str) -> str:
    return s[:2] + "*" * 6 if len(s) > 2 else "***"


def _overlaps(span: tuple[int, int], seen: list[tuple[int, int]]) -> bool:
    start, end = span
    return any(start < s_end and s_start < end for s_start, s_end in seen)


def scan_text(path: str, content: str) -> list[Finding]:
    findings: list[Finding] = []
    for lineno, line in enumerate(content.splitlines(), start=1):
        seen_spans: list[tuple[int, int]] = []
        for rule, pattern in RULES:
            for m in pattern.finditer(line):
                if rule == "generic-credential":
                    value = m.group(2)
                    span = m.span(2)
                    if is_secret_reference(value) or value.lower().startswith(PLACEHOLDERS) or _entropy(value) < 2.5:
                        continue
                else:
                    value = m.group(0)
                    span = m.span(0)
                if _overlaps(span, seen_spans):
                    continue
                seen_spans.append(span)
                findings.append(Finding(rule, path, lineno, _redact(value)))
    return findings