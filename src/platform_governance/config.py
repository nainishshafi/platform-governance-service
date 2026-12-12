"""Centralised, environment-driven settings (12-factor). No secrets in code."""
from __future__ import annotations

import os
from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class Settings:
    api_keys: frozenset[str] = field(default_factory=frozenset)
    max_blob_bytes: int = 200_000
    max_blobs: int = 100
    max_request_bytes: int = 1_000_000
    audit_max: int = 500
    audit_file: str | None = None
    docs_enabled: bool = False
    rate_limit_per_minute: int = 120

    @classmethod
    def from_env(cls) -> "Settings":
        env = os.environ.get
        keys = frozenset(k.strip() for k in env("PLATFORM_API_KEYS", "").split(",") if k.strip())
        return cls(
            api_keys=keys,
            max_blob_bytes=int(env("PLATFORM_MAX_BLOB_BYTES", "200000")),
            max_blobs=int(env("PLATFORM_MAX_BLOBS", "100")),
            max_request_bytes=int(env("PLATFORM_MAX_REQUEST_BYTES", "1000000")),
            audit_max=int(env("PLATFORM_AUDIT_MAX", "500")),
            audit_file=env("PLATFORM_AUDIT_FILE") or None,
            docs_enabled=env("PLATFORM_ENABLE_DOCS", "").lower() in {"1", "true", "yes"},
            rate_limit_per_minute=int(env("PLATFORM_RATE_LIMIT_PER_MINUTE", "120")),
        )