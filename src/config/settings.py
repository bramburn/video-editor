"""App settings loader with optional .env support.
Loads environment variables using os.environ and, if available, python-dotenv.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from typing import List

# Best-effort .env loading if python-dotenv is installed (can be disabled via SKIP_DOTENV=1)
try:
    if os.getenv("SKIP_DOTENV", "").strip().lower() not in {"1", "true", "yes", "on"}:
        from dotenv import load_dotenv  # type: ignore
        load_dotenv()  # loads from .env if present
except Exception:
    # Proceed without .env; CI or environments may inject env directly
    pass


def _getenv(name: str, default: str | None = None) -> str | None:
    val = os.getenv(name)
    if val is None:
        return default
    return val


def _getint(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, str(default)))
    except ValueError:
        return default


def _getfloat(name: str, default: float) -> float:
    try:
        return float(os.getenv(name, str(default)))
    except ValueError:
        return default


@dataclass(frozen=True)
class Settings:
    # API keys
    assemblyai_api_key: str | None
    openai_api_key: str | None
    pexels_api_key: str | None
    unsplash_access_key: str | None

    # Budgets & limits
    budget_daily_limit: float
    pexels_rate_limit_per_hour: int
    unsplash_rate_limit_per_hour: int

    # Infra
    redis_url: str | None
    postgres_dsn: str | None

    # Storage (Task 1.3)
    storage_backend: str  # "local" or "s3"
    upload_base_dir: str  # Local filesystem base path
    s3_bucket: str | None  # S3 bucket name (if storage_backend=s3)
    s3_region: str | None  # S3 region
    aws_access_key_id: str | None  # AWS credentials (optional if using IAM role)
    aws_secret_access_key: str | None

    # App
    app_env: str
    log_level: str

    @property
    def required_keys(self) -> List[str]:
        return [
            "ASSEMBLYAI_API_KEY",
            "OPENAI_API_KEY",
            "PEXELS_API_KEY",
            "UNSPLASH_ACCESS_KEY",
        ]

    def missing_required_keys(self) -> List[str]:
        missing: List[str] = []
        if not self.assemblyai_api_key:
            missing.append("ASSEMBLYAI_API_KEY")
        if not self.openai_api_key:
            missing.append("OPENAI_API_KEY")
        if not self.pexels_api_key:
            missing.append("PEXELS_API_KEY")
        if not self.unsplash_access_key:
            missing.append("UNSPLASH_ACCESS_KEY")
        return missing


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings(
        assemblyai_api_key=_getenv("ASSEMBLYAI_API_KEY"),
        openai_api_key=_getenv("OPENAI_API_KEY"),
        pexels_api_key=_getenv("PEXELS_API_KEY"),
        unsplash_access_key=_getenv("UNSPLASH_ACCESS_KEY"),
        budget_daily_limit=_getfloat("BUDGET_DAILY_LIMIT", 10.0),
        pexels_rate_limit_per_hour=_getint("PEXELS_RATE_LIMIT_PER_HOUR", 200),
        unsplash_rate_limit_per_hour=_getint("UNSPLASH_RATE_LIMIT_PER_HOUR", 50),
        redis_url=_getenv("REDIS_URL"),
        postgres_dsn=_getenv("POSTGRES_DSN"),
        storage_backend=_getenv("STORAGE_BACKEND", "local") or "local",
        upload_base_dir=_getenv("UPLOAD_BASE_DIR", "uploads") or "uploads",
        s3_bucket=_getenv("S3_BUCKET"),
        s3_region=_getenv("S3_REGION", "us-east-1"),
        aws_access_key_id=_getenv("AWS_ACCESS_KEY_ID"),
        aws_secret_access_key=_getenv("AWS_SECRET_ACCESS_KEY"),
        app_env=os.getenv("APP_ENV", "development"),
        log_level=os.getenv("LOG_LEVEL", "INFO"),
    )


def reload_settings_cache() -> None:
    """Clear cached settings (useful in tests)."""
    get_settings.cache_clear()  # type: ignore[attr-defined]

