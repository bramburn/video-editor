from __future__ import annotations

import types
import sys
import pytest

from src.api_clients.pexels_client import PexelsClient
from src.api_clients.unsplash_client import UnsplashClient
from src.api_clients.stock_media_client import StockMediaClient
from src.middleware.rate_limiter import RateLimiter


class _Resp:
    def __init__(self, payload: dict):
        self._payload = payload

    def raise_for_status(self):
        return None

    def json(self):
        return self._payload


def test_pexels_search_images(monkeypatch):
    # Fake requests.get
    def _fake_get(url, headers=None, params=None, timeout=None):
        assert "Authorization" in headers
        return _Resp({"photos": [1, 2, 3], "query": params.get("query")})

    fake_requests = types.ModuleType("requests")
    fake_requests.get = _fake_get  # type: ignore[attr-defined]
    sys.modules["requests"] = fake_requests

    client = PexelsClient(api_key="pexels-key")
    data = client.search_images(query="nature", per_page=3)
    assert data["photos"] == [1, 2, 3]


def test_unsplash_search_images(monkeypatch):
    def _fake_get(url, headers=None, params=None, timeout=None):
        assert headers["Authorization"].startswith("Client-ID ")
        return _Resp({"results": ["a", "b"]})

    fake_requests = types.ModuleType("requests")
    fake_requests.get = _fake_get  # type: ignore[attr-defined]
    sys.modules["requests"] = fake_requests

    client = UnsplashClient(access_key="unsplash-key")
    data = client.search_images(query="cats", per_page=2)
    assert data["results"] == ["a", "b"]


def test_stock_media_fallback():
    class _FailPexels:
        def search_images(self, **kwargs):
            raise RuntimeError("pexels down")

    class _OkUnsplash:
        def search_images(self, **kwargs):
            return {"ok": True, "source": "unsplash"}

    sm = StockMediaClient(pexels_client=_FailPexels(), unsplash_client=_OkUnsplash())
    out = sm.search_images("dog")
    assert out["source"] == "unsplash"


def test_rate_limit_applied(monkeypatch):
    # Demonstrate in-memory rate limit behavior on Pexels
    def _fake_get(url, headers=None, params=None, timeout=None):
        return _Resp({})

    fake_requests = types.ModuleType("requests")
    fake_requests.get = _fake_get  # type: ignore[attr-defined]
    sys.modules["requests"] = fake_requests

    limiter = RateLimiter()
    client = PexelsClient(api_key="k", limiter=limiter)
    client.rate_limit_per_hour = 2
    client.search_images(query="x")
    client.search_images(query="x")
    with pytest.raises(RuntimeError):
        client.search_images(query="x")

