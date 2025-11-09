"""AssemblyAI client wrapper.
Avoid importing the SDK at module import time.
"""
from __future__ import annotations

from typing import Optional, Any

from src.config.settings import get_settings


class AssemblyAIClient:
    def __init__(self, api_key: Optional[str] = None) -> None:
        settings = get_settings()
        self.api_key = api_key or settings.assemblyai_api_key
        if not self.api_key:
            raise ValueError("ASSEMBLYAI_API_KEY is missing. See .env.example")

    def submit_transcription(self, *, audio_url: str, **kwargs: Any) -> Any:
        """Submit a transcription job for the given audio/video URL.
        Requires the `assemblyai` SDK to be installed. Network is only attempted when called.
        """
        try:
            import assemblyai as aai  # type: ignore
        except Exception as e:
            raise ImportError(
                "assemblyai SDK not installed. Install with `uv add assemblyai`."
            ) from e

        # Newer SDKs may support Client-based usage; we use settings API for broader compatibility
        aai.settings.api_key = self.api_key  # type: ignore[attr-defined]
        transcriber = aai.Transcriber()  # type: ignore[attr-defined]
        return transcriber.transcribe(audio_url, **kwargs)


__all__ = ["AssemblyAIClient"]

