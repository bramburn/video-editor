from __future__ import annotations

import pytest

from src.celery_app import celery_app


def test_metadata_task_runs_eager(monkeypatch):
    # Run Celery tasks synchronously for tests
    celery_app.conf.task_always_eager = True
    celery_app.conf.task_eager_propagates = True

    # Patch underlying extractor to avoid ffprobe dependency
    from src.tasks import metadata as md

    def fake_extract(path: str):
        return {"format": {"duration": 1.23}, "video": {"codec": "h264"}, "audio": None}

    monkeypatch.setattr(md, "extract_metadata_local", fake_extract)

    res = md.extract_metadata_task.delay("/tmp/f.mp4")
    assert res.get(timeout=2)["video"]["codec"] == "h264"

