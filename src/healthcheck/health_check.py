"""Health check utilities for external service readiness.
Currently verifies configuration-level readiness (env keys present).
"""
from __future__ import annotations

import json
from typing import Dict, Any

from src.config.api_keys import validate_api_keys
from src.config.settings import get_settings


def get_health_status() -> Dict[str, Any]:
    settings = get_settings()
    missing = validate_api_keys(raise_on_error=False)

    services = {
        "assemblyai": {"configured": settings.assemblyai_api_key is not None},
        "openai": {"configured": settings.openai_api_key is not None},
        "pexels": {"configured": settings.pexels_api_key is not None},
        "unsplash": {"configured": settings.unsplash_access_key is not None},
    }

    overall_ok = len(missing) == 0

    return {
        "ok": overall_ok,
        "missing_keys": missing,
        "services": services,
        "app": {"env": settings.app_env, "log_level": settings.log_level},
    }


if __name__ == "__main__":
    print(json.dumps(get_health_status(), indent=2))

