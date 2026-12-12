# Implements: REQ-006
"""Bounded, thread-safe audit trail (ring buffer) with optional JSON-lines persistence."""
from __future__ import annotations

import json
import logging
import threading
from collections import deque
from datetime import datetime, timezone

log = logging.getLogger(__name__)


class AuditLog:
    def __init__(self, max_entries: int = 500, file_path: str | None = None) -> None:
        if max_entries <= 0:
            raise ValueError("max_entries must be positive")
        self._entries: deque[dict] = deque(maxlen=max_entries)
        self._file_path = file_path
        self._lock = threading.Lock()

    def record(self, actor: str, action: str, summary: str) -> None:
        entry = {"ts": datetime.now(timezone.utc).isoformat(), "actor": actor, "action": action, "summary": summary}
        line = json.dumps(entry) + "\n" if self._file_path else None
        with self._lock:
            self._entries.append(entry)
            if self._file_path and line is not None:
                try:
                    with open(self._file_path, "a", encoding="utf-8") as fh:
                        fh.write(line)
                except OSError:
                    log.exception("audit persistence failed; entry kept in memory only")

    def recent(self, limit: int = 50) -> list[dict]:
        if limit <= 0:
            return []
        with self._lock:
            return list(self._entries)[-limit:][::-1]