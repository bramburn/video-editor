from __future__ import annotations

import io
import os
import tempfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from src.api.app import create_app
from src.config.settings import reload_settings_cache
from src.celery_app import celery_app


@pytest.fixture(autouse=True)
def eager_celery(monkeypatch):
    celery_app.conf.task_always_eager = True
    celery_app.conf.task_eager_propagates = True
    celery_app.conf.task_store_eager_result = True
    celery_app.conf.result_backend = "cache+memory://"
    yield
    celery_app.conf.task_always_eager = False


def _fake_mp4_bytes():
    # Minimal bytes that pass our magic-bytes check for MP4 (ftypisom at offset 4)
    header = b"\x00\x00\x00\x18ftypisom\x00\x00\x02\x00isomiso2avc1mp41"
    return header + b"0" * 1024


@pytest.fixture
def temp_env(tmp_path, monkeypatch):
    # Use local storage in a temp dir and sqlite DB in a temp file
    uploads = tmp_path / "uploads"
    uploads.mkdir()
    monkeypatch.setenv("STORAGE_BACKEND", "local")
    monkeypatch.setenv("UPLOAD_BASE_DIR", str(uploads))
    monkeypatch.setenv("POSTGRES_DSN", f"sqlite:///{tmp_path/'test.db'}")
    # Avoid needing Redis locally for tests
    monkeypatch.delenv("REDIS_URL", raising=False)
    reload_settings_cache()
    yield


@pytest.fixture
def client(temp_env, monkeypatch):
    # Stub out ffmpeg metadata extraction so ffprobe isn't required
    from src import utils as src_utils
    from src.utils import ffmpeg_metadata as ffm

    def fake_extract_metadata_local(path: str):
        return {
            "format": {"container": "mov,mp4,m4a,3gp,3g2,mj2", "duration": 1.23, "size": 12345, "bit_rate": 456789},
            "video": {"codec": "h264", "width": 320, "height": 240, "fps": 30.0, "bit_rate": 123456, "pix_fmt": "yuv420p"},
            "audio": {"codec": "aac", "channels": 2, "sample_rate": 44100, "bit_rate": 98765},
        }

    monkeypatch.setattr(ffm, "extract_metadata_local", fake_extract_metadata_local)

    app = create_app()
    return TestClient(app)


def test_e2e_single_upload_triggers_metadata_and_status(client):
    # Upload single file
    files = {"file": ("video.mp4", io.BytesIO(_fake_mp4_bytes()), "video/mp4")}
    resp = client.post("/api/v1/video/upload", files=files)
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert data["metadata_job_id"], "metadata_job_id should be present"

    job_id = data["metadata_job_id"]

    # Query job status (in eager mode, should be SUCCESS and include result)
    status = client.get(f"/api/v1/jobs/{job_id}/status")
    assert status.status_code == 200, status.text
    s = status.json()
    assert s["state"] in {"SUCCESS", "COMPLETED", "SUCCESSFUL"}
    assert isinstance(s.get("result"), dict)
    res = s["result"]
    assert res.get("format", {}).get("container")

