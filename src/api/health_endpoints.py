"""FastAPI health endpoints (optional import).
If FastAPI isn't installed yet, this module exposes a noop `router=None`.
"""
from __future__ import annotations

from typing import Any, Dict

from src.healthcheck.health_check import get_health_status

try:
    from fastapi import APIRouter

    router = APIRouter()

    @router.get("/health", summary="Health status")
    def health() -> Dict[str, Any]:
        return get_health_status()

except Exception:
    # FastAPI not available; allow importing this module without failing.
    router = None  # type: ignore

