# app/core/security/rate_limit.py
from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Dict, Tuple


@dataclass
class RateLimitConfig:
    # 30 requests per 60 seconds
    requests: int = 30
    window_seconds: int = 60


class InMemoryRateLimiter:
    """
    Sliding window (simple).
    NOTE: In-memory => per-process (if you run multiple workers, each worker has its own limit).
    """
    def __init__(self, cfg: RateLimitConfig) -> None:
        self.cfg = cfg
        # key -> (window_start_ts, count)
        self._buckets: Dict[str, Tuple[float, int]] = {}

    def allow(self, key: str) -> tuple[bool, int, int]:
        """
        returns: (allowed, remaining, reset_in_seconds)
        """
        now = time.time()
        win = self.cfg.window_seconds
        limit = self.cfg.requests

        window_start, count = self._buckets.get(key, (now, 0))

        # reset window
        if now - window_start >= win:
            window_start, count = now, 0

        if count >= limit:
            reset_in = int(win - (now - window_start))
            return False, 0, max(reset_in, 0)

        count += 1
        self._buckets[key] = (window_start, count)

        remaining = max(limit - count, 0)
        reset_in = int(win - (now - window_start))
        return True, remaining, max(reset_in, 0)
