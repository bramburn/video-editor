from __future__ import annotations

import types
import sys

from src.api_clients.assemblyai_client import AssemblyAIClient


class _Settings:
    def __init__(self):
        self.api_key = None


class _Transcriber:
    def transcribe(self, audio_url: str, **kwargs):
        return {"id": "fake", "status": "queued", "audio_url": audio_url}


def test_assemblyai_client_initialization_and_transcribe(monkeypatch):
    # Fake assemblyai module
    fake_mod = types.ModuleType("assemblyai")
    fake_mod.settings = _Settings()  # type: ignore[attr-defined]
    fake_mod.Transcriber = _Transcriber  # type: ignore[attr-defined]
    sys.modules["assemblyai"] = fake_mod

    client = AssemblyAIClient(api_key="abc123")
    resp = client.submit_transcription(audio_url="https://example.com/a.mp3")
    assert resp["status"] == "queued"
    assert resp["audio_url"].endswith("a.mp3")
    # settings.api_key should be set
    assert fake_mod.settings.api_key == "abc123"

