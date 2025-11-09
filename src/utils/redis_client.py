from __future__ import annotations

from functools import lru_cache
from typing import Optional

try:
    import redis.asyncio as redis  # type: ignore
except Exception:  # pragma: no cover
    redis = None  # type: ignore

from src.config.settings import get_settings


@lru_cache(maxsize=1)
def get_redis() -> "redis.Redis":  # type: ignore[name-defined]
    """Return a cached asyncio Redis client based on REDIS_URL.

    Uses redis.asyncio to work with FastAPI async endpoints.
    """
    if redis is None:
        raise RuntimeError("redis package not installed. Install with `uv add redis`.\n")

    settings = (
        get_settings.__wrapped__()  # bypass lru in tests when monkeypatched
        if hasattr(get_settings, "__wrapped__")
        else get_settings()
    )
    url: Optional[str] = settings.redis_url if hasattr(settings, "redis_url") else None
    if not url:
        # Fall back to localhost default if not configured
        url = "redis://localhost:6379/0"
    return redis.from_url(url, decode_responses=True)

