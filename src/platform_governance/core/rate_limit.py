# Implements: REQ-009
"""Fixed-window, in-memory rate limiter with an injectable clock and a bounded key table."""
from __future__ import annotations

import threading
import time
from dataclasses import dataclass
from typing import Callable


@dataclass(slots=True)
class _Bucket:
    started_at: float
    count: int


class RateLimiter:
    def __init__(self, limit_per_window: int, window: float = 60.0,
                 clock: Callable[[], float] = time.monotonic, max_keys: int = 10_000) -> None:
        if limit_per_window > 0:
            if window <= 0:
                raise ValueError("window must be positive")
            if max_keys <= 0:
                raise ValueError("max_keys must be positive")
        self._limit, self._window, self._clock, self._max_keys = limit_per_window, window, clock, max_keys
        self._buckets: dict[str, _Bucket] = {}
        self._lock = threading.Lock()

    def allow(self, key: str) -> bool:
        if self._limit <= 0:
            return True
        now = self._clock()
        with self._lock:
            bucket = self._buckets.get(key)
            if bucket is None or now - bucket.started_at >= self._window:
                self._buckets.pop(key, None)
                if len(self._buckets) >= self._max_keys:
                    self._evict(now)
                bucket = self._buckets[key] = _Bucket(now, 0)
            bucket.count += 1
            return bucket.count <= self._limit

    def _evict(self, now: float) -> None:
        self._buckets = {k: b for k, b in self._buckets.items() if now - b.started_at < self._window}
        if len(self._buckets) >= self._max_keys and self._buckets:  # still full: drop the oldest entry
            self._buckets.pop(next(iter(self._buckets)))