from __future__ import annotations

import shutil
import tempfile
from io import BytesIO

import pytest

from src.api.app import create_app


class FakeRedis:
    def __init__(self) -> None:
        self._counters: dict[str, int] = {}
        self._ttl: dict[str, int] = {}

    async def incr(self, key: str) -> int:
        self._counters[key] = self._counters.get(key, 0) + 1
        return self._counters[key]

    async def expire(self, key: str, seconds: int) -> None:
        self._ttl[key] = seconds


@pytest.fixture
def temp_storage_dir():
    d = tempfile.mkdtemp()
    try:
        yield d
    finally:
        shutil.rmtree(d, ignore_errors=True)


def _client_with_patches(monkeypatch, temp_storage_dir, fake_redis: FakeRedis):
    # Patch storage backend to local temp dir to avoid S3 in tests
    from src.utils.storage import LocalStorageBackend
    import src.api.v1.upload as upload_module

    def fake_get_storage_backend():
        return LocalStorageBackend(base_dir=temp_storage_dir)

    monkeypatch.setattr(upload_module, "get_storage_backend", fake_get_storage_backend)

    # Patch Redis client factory used by rate limiter
    import src.utils.rate_limit as rl
    monkeypatch.setattr(rl, "get_redis", lambda: fake_redis)

    try:
        from fastapi.testclient import TestClient
    except Exception:
        pytest.skip("fastapi.testclient not available")

    app = create_app()
    return TestClient(app)


def test_rate_limit_init_endpoint(monkeypatch, temp_storage_dir):
    fake = FakeRedis()
    client = _client_with_patches(monkeypatch, temp_storage_dir, fake)

    # 10 allowed
    for _ in range(10):
        r = client.post("/api/v1/video/upload/init")
        assert r.status_code == 200

    # 11th should be rate-limited
    r = client.post("/api/v1/video/upload/init")
    assert r.status_code == 429
    assert "Rate limit exceeded" in r.text

