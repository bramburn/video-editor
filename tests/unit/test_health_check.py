"""Unit tests for health check service.
"""
from __future__ import annotations

from src.healthcheck.health_check import get_health_status


def test_health_status_shape():
    data = get_health_status()
    assert isinstance(data, dict)
    assert "ok" in data and "services" in data and "missing_keys" in data
    assert set(["assemblyai", "openai", "pexels", "unsplash"]) <= set(data["services"].keys())

