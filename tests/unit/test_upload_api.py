from __future__ import annotations

import tempfile
import shutil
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
    return b"\x00\x00\x00\x18" + b"ftypisom" + b"\x00\x00\x00\x00" + b"\x00" * 128


def test_upload_uses_storage_backend(monkeypatch, temp_storage_dir):
    # Patch storage backend to local temp dir
    from src.utils.storage import LocalStorageBackend

    def fake_get_storage_backend():
        return LocalStorageBackend(base_dir=temp_storage_dir)

    # Patch in the upload module
    import src.api.v1.upload as upload_module
    monkeypatch.setattr(upload_module, "get_storage_backend", fake_get_storage_backend)

    app = create_app()

    try:
        from fastapi.testclient import TestClient
    except Exception:
        pytest.skip("fastapi.testclient not available")

    client = TestClient(app)

    resp = client.post(
        "/api/v1/video/upload",
        files={
            "file": ("video.mp4", _mp4_bytes(), "video/mp4"),
        },
    )
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert data["status"] == "uploaded"
    assert data["upload_id"]
    assert data["storage_path"].endswith(".mp4")

    # Verify file persisted in temp storage
    saved = Path(temp_storage_dir) / Path(data["storage_path"])
    assert saved.exists()
    assert saved.stat().st_size > 0

