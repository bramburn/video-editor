from __future__ import annotations

import time

from src.middleware.rate_limiter import RateLimiter


def test_rate_limiter_allows_then_blocks():
    rl = RateLimiter()
    key = "test:key"
    # Allow 3 hits in a long window
    assert rl.allow(key, limit=3, window_seconds=3600) is True
    assert rl.allow(key, limit=3, window_seconds=3600) is True
    assert rl.allow(key, limit=3, window_seconds=3600) is True
    # 4th should be blocked
    assert rl.allow(key, limit=3, window_seconds=3600) is False


def test_rate_limiter_rolls_window():
    rl = RateLimiter()
    key = "test:window"
    assert rl.allow(key, limit=1, window_seconds=0) is True
    # With 0-second window, the next call should roll off immediately
    time.sleep(0.01)
    assert rl.allow(key, limit=1, window_seconds=0) is True

