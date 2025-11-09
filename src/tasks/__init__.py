from __future__ import annotations

# Re-export tasks so Celery can auto-discover when including this package
from .metadata import extract_metadata_task  # noqa: F401

