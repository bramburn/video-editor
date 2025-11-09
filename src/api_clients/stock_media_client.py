"""Stock media client with fallback across Pexels and Unsplash.
No network logic here; delegates to provided client instances.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional


class StockMediaClient:
    def __init__(self, *, pexels_client: Any | None = None, unsplash_client: Any | None = None) -> None:
        self._pexels = pexels_client
        self._unsplash = unsplash_client

    def search_videos(self, query: str, *, per_page: int = 10) -> Dict[str, Any]:
        # Prefer Pexels for videos
        if self._pexels is not None:
            try:
                return self._pexels.search_videos(query=query, per_page=per_page)
            except Exception:
                pass
        if self._unsplash is not None:
            # Unsplash focuses on images; implement a fallback policy
            try:
                return self._unsplash.search_videos(query=query, per_page=per_page)
            except Exception:
                pass
        raise RuntimeError("No stock media provider available or all failed")

    def search_images(self, query: str, *, per_page: int = 10) -> Dict[str, Any]:
        # Prefer Pexels; Unsplash is a good backup for images
        if self._pexels is not None:
            try:
                return self._pexels.search_images(query=query, per_page=per_page)
            except Exception:
                pass
        if self._unsplash is not None:
            try:
                return self._unsplash.search_images(query=query, per_page=per_page)
            except Exception:
                pass
        raise RuntimeError("No stock media provider available or all failed")


__all__ = ["StockMediaClient"]

