"""Pexels API client (skeleton) with rate limiting.
Uses requests. Requires PEXELS_API_KEY.
"""
from __future__ import annotations

from typing import Any, Dict, Optional

from src.config.settings import get_settings
from src.middleware.rate_limiter import RateLimiter


class PexelsClient:
    BASE_URL = "https://api.pexels.com"

    def __init__(self, api_key: Optional[str] = None, *, limiter: Optional[RateLimiter] = None) -> None:
        settings = get_settings()
        self.api_key = api_key or settings.pexels_api_key
        if not self.api_key:
            raise ValueError("PEXELS_API_KEY is missing. See .env.example")
        self.limiter = limiter or RateLimiter()
        self.rate_limit_per_hour = settings.pexels_rate_limit_per_hour

    def _headers(self) -> Dict[str, str]:
        return {"Authorization": self.api_key or ""}

    def _check_limit(self, key: str) -> None:
        allowed = self.limiter.allow(key, limit=self.rate_limit_per_hour, window_seconds=3600)
        if not allowed:
            raise RuntimeError("Pexels rate limit exceeded (simulated in-memory limit)")

    def search_videos(self, *, query: str, per_page: int = 10) -> Dict[str, Any]:
        self._check_limit("pexels:videos")
        try:
            import requests  # type: ignore
        except Exception as e:
            raise ImportError("requests not installed. Install with `uv add requests`.") from e
        url = f"{self.BASE_URL}/videos/search"
        r = requests.get(url, headers=self._headers(), params={"query": query, "per_page": per_page}, timeout=10)
        r.raise_for_status()
        return r.json()

    def search_images(self, *, query: str, per_page: int = 10) -> Dict[str, Any]:
        self._check_limit("pexels:images")
        try:
            import requests  # type: ignore
        except Exception as e:
            raise ImportError("requests not installed. Install with `uv add requests`.") from e
        url = f"{self.BASE_URL}/v1/search"
        r = requests.get(url, headers=self._headers(), params={"query": query, "per_page": per_page}, timeout=10)
        r.raise_for_status()
        return r.json()


__all__ = ["PexelsClient"]

