"""Unsplash API client (skeleton) with rate limiting.
Uses requests. Requires UNSPLASH_ACCESS_KEY.
"""
from __future__ import annotations

from typing import Any, Dict, Optional

from src.config.settings import get_settings
from src.middleware.rate_limiter import RateLimiter


class UnsplashClient:
    BASE_URL = "https://api.unsplash.com"

    def __init__(self, access_key: Optional[str] = None, *, limiter: Optional[RateLimiter] = None) -> None:
        settings = get_settings()
        self.access_key = access_key or settings.unsplash_access_key
        if not self.access_key:
            raise ValueError("UNSPLASH_ACCESS_KEY is missing. See .env.example")
        self.limiter = limiter or RateLimiter()
        self.rate_limit_per_hour = settings.unsplash_rate_limit_per_hour

    def _headers(self) -> Dict[str, str]:
        return {"Authorization": f"Client-ID {self.access_key}"}

    def _check_limit(self, key: str) -> None:
        allowed = self.limiter.allow(key, limit=self.rate_limit_per_hour, window_seconds=3600)
        if not allowed:
            raise RuntimeError("Unsplash rate limit exceeded (simulated in-memory limit)")

    def search_images(self, *, query: str, per_page: int = 10) -> Dict[str, Any]:
        self._check_limit("unsplash:images")
        try:
            import requests  # type: ignore
        except Exception as e:
            raise ImportError("requests not installed. Install with `uv add requests`.") from e
        url = f"{self.BASE_URL}/search/photos"
        r = requests.get(url, headers=self._headers(), params={"query": query, "per_page": per_page}, timeout=10)
        r.raise_for_status()
        return r.json()

    # Unsplash does not provide videos; keep for API compatibility
    def search_videos(self, *, query: str, per_page: int = 10) -> Dict[str, Any]:
        raise NotImplementedError("Unsplash does not provide a videos search API")


__all__ = ["UnsplashClient"]

