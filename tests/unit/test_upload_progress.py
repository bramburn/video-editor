from __future__ import annotations

import shutil
import tempfile
from hashlib import md5
from io import BytesIO
from typing import Any

import pytest

from src.api.app import create_app


class FakeRedis:
    def __init__(self) -> None:
        self._store: dict[str, dict[str, str]] = {}

    async def hset(self, key: str, mapping: dict[str, Any] | None = None, **kwargs: Any) -> None:
        d = self._store.setdefault(key, {})
        if mapping:
            for k, v in mapping.items():
                d[str(k)] = str(v)
        for k, v in kwargs.items():
            d[str(k)] = str(v)

    async def hincrby(self, key: str, field: str, amount: int = 1) -> int:
        d = self._store.setdefault(key, {})
        cur = int(d.get(field, "0"))
        cur += int(amount)
        d[field] = str(cur)
        return cur

    async def hgetall(self, key: str) -> dict[str, str]:
        return dict(self._store.get(key, {}))


@pytest.fixture
def temp_storage_dir():
    d = tempfile.mkdtemp()
    try:
        yield d
    finally:
        shutil.rmtree(d, ignore_errors=True)


def _client_with_local_storage_and_fake_redis(monkeypatch, temp_storage_dir, fake_redis: FakeRedis):
    # Patch storage backend to local temp dir
    from src.utils.storage import LocalStorageBackend
    import src.api.v1.upload as upload_module

    def fake_get_storage_backend():
        return LocalStorageBackend(base_dir=temp_storage_dir)

    monkeypatch.setattr(upload_module, "get_storage_backend", fake_get_storage_backend)

    # Patch Redis client factory to our fake
    monkeypatch.setattr(upload_module, "get_redis", lambda: fake_redis)

    try:
        from fastapi.testclient import TestClient
    except Exception:
        pytest.skip("fastapi.testclient not available")

    app = create_app()
    return TestClient(app)


def _mp4_bytes() -> bytes:
    # Minimal valid MP4 header per validator (ftypisom)
    return b"\x00\x00\x00\x18" + b"ftypisom" + b"\x00\x00\x00\x00" + b"0" * 2048


def test_progress_updates_on_chunk_and_complete(monkeypatch, temp_storage_dir):
    fake = FakeRedis()
    client = _client_with_local_storage_and_fake_redis(monkeypatch, temp_storage_dir, fake)

    # Init session
    r = client.post("/api/v1/video/upload/init")
    assert r.status_code == 200
    upload_id = r.json()["upload_id"]

    # Two chunks
    content = _mp4_bytes()
    mid = len(content) // 2
    chunks = [content[:mid], content[mid:]]

    for idx, chunk in enumerate(chunks):
        checksum = md5(chunk).hexdigest()
        resp = client.post(
            "/api/v1/video/upload/chunk",
            data={"upload_id": upload_id, "index": idx, "total_chunks": len(chunks), "checksum": checksum},
            files={"chunk": (f"part{idx}", BytesIO(chunk), "application/octet-stream")},
        )
        assert resp.status_code == 200
        # Check progress in fake redis
        key = f"progress:upload:{upload_id}"
        state = fake._store.get(key, {})
        assert state.get("received_chunks") == str(idx + 1)
        assert state.get("status") == "in_progress"

    # Complete
    resp = client.post(
        "/api/v1/video/upload/complete",
        data={
            "upload_id": upload_id,
            "filename": "video.mp4",
            "total_chunks": len(chunks),
            "content_type": "video/mp4",
        },
    )
    assert resp.status_code == 200

    # Final state should be uploaded
    key = f"progress:upload:{upload_id}"
    state = fake._store.get(key, {})
    assert state.get("status") == "uploaded"

