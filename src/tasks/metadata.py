from __future__ import annotations

from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Any, Dict, Optional

from src.celery_app import celery_app
from src.config.settings import get_settings
from src.utils.ffmpeg_metadata import extract_metadata_local
from src.db.session import create_all, session_scope
from src.models.video_metadata import VideoMetadata


@celery_app.task(name="metadata.extract")
def extract_metadata_task(path: str) -> Dict[str, Any]:
    """Extract media metadata from a local filesystem path.

    Kept for backwards compatibility and unit tests. Does not persist.
    """
    return extract_metadata_local(path)


def _download_s3_to_temp(bucket: str, key: str,
                         region: Optional[str],
                         aws_access_key_id: Optional[str],
                         aws_secret_access_key: Optional[str]) -> str:
    import boto3  # type: ignore

    client = boto3.client(
        "s3",
        region_name=region or "us-east-1",
        aws_access_key_id=aws_access_key_id,
        aws_secret_access_key=aws_secret_access_key,
    )
    tmp = NamedTemporaryFile(delete=False, suffix=Path(key).suffix)
    client.download_file(bucket, key, tmp.name)
    tmp.close()
    return tmp.name


@celery_app.task(name="metadata.extract_and_store")
def extract_and_store_metadata_task(upload_id: str, storage_path: str) -> Dict[str, Any]:
    """Extract metadata for an uploaded file and persist to database.

    storage_path is the path returned by the storage backend:
    - local: relative path under UPLOAD_BASE_DIR
    - s3: object key within the configured bucket
    """
    settings = get_settings()

    # Resolve to a local file path for probing
    local_path: Optional[str] = None
    if (settings.storage_backend or "local").lower() == "s3":
        if not settings.s3_bucket:
            raise RuntimeError("S3_BUCKET must be configured to resolve S3 object")
        local_path = _download_s3_to_temp(
            settings.s3_bucket,
            storage_path,
            settings.s3_region,
            settings.aws_access_key_id,
            settings.aws_secret_access_key,
        )
    else:
        # Local storage; storage_path is relative to upload_base_dir
        base = Path(settings.upload_base_dir or "uploads").resolve()
        local_path = str((base / storage_path).resolve())

    meta = extract_metadata_local(local_path)

    # Persist to DB
    create_all()  # ensure tables exist
    with session_scope() as session:
        rec = VideoMetadata(
            upload_id=upload_id,
            storage_path=storage_path,
            container=meta.get("format", {}).get("container"),
            duration=meta.get("format", {}).get("duration"),
            size_bytes=meta.get("format", {}).get("size"),
            bit_rate=meta.get("format", {}).get("bit_rate"),
            v_codec=(meta.get("video") or {}).get("codec"),
            v_width=(meta.get("video") or {}).get("width"),
            v_height=(meta.get("video") or {}).get("height"),
            v_fps=(meta.get("video") or {}).get("fps"),
            v_bit_rate=(meta.get("video") or {}).get("bit_rate"),
            v_pix_fmt=(meta.get("video") or {}).get("pix_fmt"),
            a_codec=(meta.get("audio") or {}).get("codec"),
            a_channels=(meta.get("audio") or {}).get("channels"),
            a_sample_rate=(meta.get("audio") or {}).get("sample_rate"),
            a_bit_rate=(meta.get("audio") or {}).get("bit_rate"),
            raw=meta,
        )
        session.add(rec)

    # Best-effort cleanup of temp file
    try:
        if (settings.storage_backend or "local").lower() == "s3":
            Path(local_path).unlink(missing_ok=True)  # type: ignore[arg-type]
    except Exception:
        pass

    return meta

