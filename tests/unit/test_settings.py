"""Unit tests for settings loader and API key validation.
These tests do not require external packages.
"""
from __future__ import annotations

import os
from importlib import reload

import src.config.settings as settings_mod
import src.config.api_keys as api_keys_mod


def test_settings_defaults_from_env(monkeypatch):
    # Ensure .env is not loaded during this test
    monkeypatch.setenv("SKIP_DOTENV", "1")
    monkeypatch.setenv("BUDGET_DAILY_LIMIT", "12.5")
    reload(settings_mod)
    settings_mod.reload_settings_cache()
    s = settings_mod.get_settings()
    assert s.budget_daily_limit == 12.5


def test_missing_required_keys(monkeypatch):
    # Ensure .env is not loaded during this test
    monkeypatch.setenv("SKIP_DOTENV", "1")
    # Ensure keys are absent
    for k in [
        "ASSEMBLYAI_API_KEY",
        "OPENAI_API_KEY",
        "PEXELS_API_KEY",
        "UNSPLASH_ACCESS_KEY",
    ]:
        monkeypatch.delenv(k, raising=False)

    reload(settings_mod)
    settings_mod.reload_settings_cache()
    reload(api_keys_mod)
    missing = api_keys_mod.validate_api_keys(raise_on_error=False)
    assert set(missing) == {
        "ASSEMBLYAI_API_KEY",
        "OPENAI_API_KEY",
        "PEXELS_API_KEY",
        "UNSPLASH_ACCESS_KEY",
    }

