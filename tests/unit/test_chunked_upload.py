from __future__ import annotations

import shutil
import tempfile
from hashlib import md5
from io import BytesIO
from pathlib import Path

import pytest

from src.api.app import create_app


@pytest.fixture
def temp_storage_dir():
    d = tempfile.mkdtemp()
    try:
        yield d
    finally:
        shutil.rmtree(d, ignore_errors=True)


def _mp4_bytes() -> bytes:
    # Minimal valid MP4 header per validator (ftypisom)
    return b"\x00\x00\x00\x18" + b"ftypisom" + b"\x00\x00\x00\x00" + b"0" * 2048


def _client_with_local_storage(monkeypatch, temp_storage_dir):
    # Patch storage backend to local temp dir
    from src.utils.storage import LocalStorageBackend
    import src.api.v1.upload as upload_module

    def fake_get_storage_backend():
        return LocalStorageBackend(base_dir=temp_storage_dir)

    monkeypatch.setattr(upload_module, "get_storage_backend", fake_get_storage_backend)

    try:
        from fastapi.testclient import TestClient
    except Exception:
        pytest.skip("fastapi.testclient not available")

    app = create_app()
    return TestClient(app)


def test_init_upload(monkeypatch, temp_storage_dir):
    client = _client_with_local_storage(monkeypatch, temp_storage_dir)
    resp = client.post("/api/v1/video/upload/init")
    assert resp.status_code == 200
    data = resp.json()
    assert "upload_id" in data and data["upload_id"]
    assert isinstance(data["chunk_size"], int) and data["chunk_size"] > 0


def test_chunked_upload_end_to_end(monkeypatch, temp_storage_dir):
    client = _client_with_local_storage(monkeypatch, temp_storage_dir)

    # 1) Init session
    r = client.post("/api/v1/video/upload/init")
    up = r.json()
    upload_id = up["upload_id"]

    # 2) Split content into 2 chunks
    content = _mp4_bytes()
    mid = len(content) // 2
    chunks = [content[:mid], content[mid:]]

    # 3) Upload chunks with checksum
    for idx, chunk in enumerate(chunks):
        checksum = md5(chunk).hexdigest()
        resp = client.post(
            "/api/v1/video/upload/chunk",
            data={"upload_id": upload_id, "index": idx, "total_chunks": len(chunks), "checksum": checksum},
            files={"chunk": (f"part{idx}", BytesIO(chunk), "application/octet-stream")},
        )
        assert resp.status_code == 200
        ack = resp.json()
        assert ack["index"] == idx
        assert ack["received_bytes"] == len(chunk)

    # 4) Complete upload
    resp = client.post(
        "/api/v1/video/upload/complete",
        data={
            "upload_id": upload_id,
            "filename": "video.mp4",
            "total_chunks": len(chunks),
            "content_type": "video/mp4",
        },
    )
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert data["status"] == "uploaded"
    assert data["upload_id"] == upload_id

    # Verify file persisted
    saved = Path(temp_storage_dir) / Path(data["storage_path"])  # forward-slash safe
    assert saved.exists()
    assert saved.stat().st_size == len(content)


def test_chunk_checksum_mismatch(monkeypatch, temp_storage_dir):
    client = _client_with_local_storage(monkeypatch, temp_storage_dir)

    up = client.post("/api/v1/video/upload/init").json()
    upload_id = up["upload_id"]

    bad_chunk = b"abc123"
    resp = client.post(
        "/api/v1/video/upload/chunk",
        data={"upload_id": upload_id, "index": 0, "total_chunks": 1, "checksum": md5(b"different").hexdigest()},
        files={"chunk": ("part0", BytesIO(bad_chunk), "application/octet-stream")},
    )
    assert resp.status_code == 400
    assert "Checksum mismatch" in resp.text


def test_complete_missing_chunk(monkeypatch, temp_storage_dir):
    client = _client_with_local_storage(monkeypatch, temp_storage_dir)

    # Init
    up = client.post("/api/v1/video/upload/init").json()
    upload_id = up["upload_id"]

    # Upload only chunk 0, but declare 2 total
    part0 = _mp4_bytes()[:64]
    r0 = client.post(
        "/api/v1/video/upload/chunk",
        data={"upload_id": upload_id, "index": 0, "total_chunks": 2},
        files={"chunk": ("part0", BytesIO(part0), "application/octet-stream")},
    )
    assert r0.status_code == 200

    # Complete should fail due to missing chunk 1
    resp = client.post(
        "/api/v1/video/upload/complete",
        data={
            "upload_id": upload_id,
            "filename": "video.mp4",
            "total_chunks": 2,
            "content_type": "video/mp4",
        },
    )
    assert resp.status_code == 400
    assert "Missing chunk 1" in resp.text

