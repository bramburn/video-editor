from __future__ import annotations

import time
from typing import Optional

try:
    from fastapi import HTTPException, Request
except Exception:  # pragma: no cover
    HTTPException = None  # type: ignore
    Request = None  # type: ignore

from src.utils.redis_client import get_redis


def _caller_id_from_request(request: "Request") -> str:  # type: ignore[name-defined]
    # Prefer explicit API key if provided
    api_key = (
        request.headers.get("X-Api-Key")
        or request.headers.get("X-API-Key")
        or request.headers.get("x-api-key")
    )
    if api_key:
        return f"key:{api_key}"

    # Fall back to X-Forwarded-For first IP
    xff = request.headers.get("X-Forwarded-For") or request.headers.get("x-forwarded-for")
    if xff:
        ip = xff.split(",")[0].strip()
        if ip:
            return f"ip:{ip}"

    # Finally, FastAPI's client host
    host = getattr(getattr(request, "client", None), "host", None) or "anonymous"
    return f"ip:{host}"


async def enforce_rate_limit(
    request: "Request",  # type: ignore[name-defined]
    limit: int = 10,
    window_seconds: int = 60,
    bucket: str = "uploads",
) -> None:
    """Simple fixed-window limiter using Redis INCR + EXPIRE.

    Scope key is composed of (bucket, caller-id, window).
    Fails open (no blocking) if Redis is unavailable.
    """
    # If FastAPI not installed, do nothing (used in doc-only envs)
    if HTTPException is None:
        return

    ident = _caller_id_from_request(request)
    window = int(time.time()) // window_seconds
    key = f"rate:{bucket}:{ident}:{window}"

    try:
        r = get_redis()
        current = await r.incr(key)
        if int(current) == 1:
            # First hit in window — set TTL to window size
            await r.expire(key, window_seconds)
        if int(current) > limit:
            raise HTTPException(status_code=429, detail="Rate limit exceeded")
    except HTTPException:
        raise
    except Exception:
        # Fail-open on Redis errors to avoid breaking uploads
        return

