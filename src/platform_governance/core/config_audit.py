# Implements: REQ-003
"""Cross-environment configuration audit: drift, plaintext secrets, unsafe prod settings."""
from __future__ import annotations

import re
from dataclasses import dataclass
from urllib.parse import urlsplit

from .references import is_secret_reference

NON_SECRET_SUFFIX = ("_TTL", "_SECONDS", "_MINUTES", "_ENABLED", "_LENGTH")
SENSITIVE_KEY = re.compile(r"(?i)(password|passwd|secret|token|api[_-]?key|private[_-]?key|credential)")
TRUTHY = {"1", "true", "yes"}


@dataclass(frozen=True, slots=True)
class ConfigFinding:
    code: str
    severity: str
    detail: str
    key: str | None = None
    env: str | None = None


def audit_environments(envs: dict[str, dict[str, str]]) -> list[ConfigFinding]:
    findings: list[ConfigFinding] = []
    all_keys = set().union(*(e.keys() for e in envs.values())) if envs else set()
    for key in sorted(all_keys):
        missing = sorted(name for name, cfg in envs.items() if key not in cfg)
        if missing:
            findings.append(ConfigFinding("CONFIG_DRIFT", "medium", f"missing in: {', '.join(missing)}", key=key))
    for env, cfg in envs.items():
        for key, value in cfg.items():
            if (SENSITIVE_KEY.search(key) and not key.upper().endswith(NON_SECRET_SUFFIX)
                    and not is_secret_reference(value)):
                findings.append(ConfigFinding(
                    "PLAINTEXT_SECRET", "high",
                    "sensitive key must reference a secret manager (vault://, aws-sm://, ssm://, eso://)",
                    key=key, env=env))
        if env.lower() in {"prod", "production"}:
            for key, value in cfg.items():
                if key.upper() == "DEBUG" and value.strip().lower() in TRUTHY:
                    findings.append(ConfigFinding("PROD_DEBUG_ENABLED", "high", "debug must be off in production",
                                                  key=key, env=env))
                parsed = urlsplit(value.strip())
                if parsed.scheme.lower() == "http" and (parsed.hostname or "").lower() not in {"localhost", "127.0.0.1", "::1"}:
                    findings.append(ConfigFinding("PROD_INSECURE_URL", "medium", "use https in production",
                                                  key=key, env=env))
    return findings