from __future__ import annotations

"""Upload path utilities (Task 1.3: structured local storage + S3 prep).
Directory structure: /uploads/{user_id}/{date}/{upload_id}/{filename}
"""
from pathlib import Path
from datetime import datetime
from typing import Optional

from src.config.settings import get_settings


def get_upload_base_dir() -> Path:
    """Get the configured upload base directory."""
    settings = get_settings()
    return Path(settings.upload_base_dir)


def ensure_upload_dir() -> Path:
    """Ensure the base upload directory exists."""
    base = get_upload_base_dir()
    base.mkdir(parents=True, exist_ok=True)
    return base


def generate_upload_path(
    upload_id: str,
    filename: str,
    user_id: Optional[str] = None,
    date: Optional[str] = None,
) -> Path:
    """Generate structured upload path: /uploads/{user_id}/{date}/{upload_id}/{filename}.

    Args:
        upload_id: Unique upload identifier
        filename: Original filename
        user_id: User identifier (defaults to "anonymous" if not provided)
        date: Date string YYYY-MM-DD (defaults to today if not provided)

    Returns:
        Full path to the upload file
    """
    base = ensure_upload_dir()

    # Default user_id and date if not provided
    if user_id is None:
        user_id = "anonymous"
    if date is None:
        date = datetime.utcnow().strftime("%Y-%m-%d")

    # Build structured path
    upload_dir = base / user_id / date / upload_id
    upload_dir.mkdir(parents=True, exist_ok=True)

    return upload_dir / filename


def generate_temp_upload_path(upload_id: str, filename: str) -> Path:
    """Generate temporary upload path (backward compatibility).
    Uses /uploads/tmp/{upload_id}/{filename} for Week 1 tasks.
    """
    base = ensure_upload_dir() / "tmp" / upload_id
    base.mkdir(parents=True, exist_ok=True)
    return base / filename


def chunk_dir(upload_id: str) -> Path:
    """Directory to hold chunks for an upload: /uploads/tmp/{upload_id}/chunks"""
    base = ensure_upload_dir() / "tmp" / upload_id / "chunks"
    base.mkdir(parents=True, exist_ok=True)
    return base


def chunk_path(upload_id: str, index: int) -> Path:
    """Full path for a specific chunk index."""
    return chunk_dir(upload_id) / f"{index}.part"

