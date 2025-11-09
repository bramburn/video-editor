"""API key validation helpers.
Ensures mandatory API keys are present before making outbound API calls.
"""
from __future__ import annotations

from typing import List

from .settings import get_settings


def validate_api_keys(raise_on_error: bool = True) -> List[str]:
    """Validate presence of required API keys.

    Returns a list of missing keys. If `raise_on_error` is True and any keys are
    missing, raises a ValueError with guidance.
    """
    settings = get_settings()
    missing = settings.missing_required_keys()
    if missing and raise_on_error:
        msg = (
            "Missing required API keys: "
            + ", ".join(missing)
            + "\nPlease add them to your environment or .env file.\n"
            + "See .env.example for variable names."
        )
        raise ValueError(msg)
    return missing


__all__ = ["validate_api_keys"]

