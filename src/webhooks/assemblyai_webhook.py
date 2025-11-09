"""AssemblyAI webhook endpoints (optional FastAPI import).
Exposes POST /webhooks/assemblyai to receive transcription callbacks.
"""
from __future__ import annotations

from typing import Any, Dict

try:
    from fastapi import APIRouter, Request

    router = APIRouter()

    @router.post("/webhooks/assemblyai", summary="AssemblyAI webhook")
    async def assemblyai_webhook(request: Request) -> Dict[str, Any]:
        payload = await request.json()
        # TODO: verify signatures if available; process payload
        return {"ok": True, "received": bool(payload)}

except Exception:
    router = None  # type: ignore

