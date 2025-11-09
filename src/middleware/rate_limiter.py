"""Lightweight in-memory rate limiter (per-key, per-window).
Intended for development/testing; production should use Redis or similar.
"""
from __future__ import annotations

import time
from collections import deque
from dataclasses import dataclass, field
from threading import Lock
from typing import Deque, Dict


@dataclass
class _Bucket:
    hits: Deque[float] = field(default_factory=deque)


class RateLimiter:
    def __init__(self) -> None:
        self._buckets: Dict[str, _Bucket] = {}
        self._lock = Lock()

    def _get_bucket(self, key: str) -> _Bucket:
        with self._lock:
            b = self._buckets.get(key)
            if b is None:
                b = _Bucket()
                self._buckets[key] = b
            return b

    def allow(self, key: str, *, limit: int, window_seconds: int) -> bool:
        """Return True if the call is allowed under (limit/window_seconds).
        """
        now = time.time()
        bucket = self._get_bucket(key)

        # Evict old timestamps
        cutoff = now - window_seconds
        while bucket.hits and bucket.hits[0] <= cutoff:
            bucket.hits.popleft()

        if len(bucket.hits) < limit:
            bucket.hits.append(now)
            return True
        return False


__all__ = ["RateLimiter"]

