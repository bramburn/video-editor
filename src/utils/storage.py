from __future__ import annotations

"""Storage abstraction layer (Task 1.3: local + S3 support).
Provides unified interface for local filesystem and S3 storage.
"""
from pathlib import Path
from typing import Protocol, BinaryIO
from datetime import datetime, timezone

from src.config.settings import get_settings


class StorageBackend(Protocol):
    """Protocol for storage backends."""

    def save(
        self,
        file_obj: BinaryIO,
        upload_id: str,
        filename: str,
        user_id: str | None = None,
        date: str | None = None,
    ) -> str:
        """Save file and return storage path/key."""
        ...

    def get_url(self, path: str) -> str:
        """Get URL for accessing the file."""
        ...

    def delete(self, path: str) -> None:
        """Delete file from storage."""
        ...


class LocalStorageBackend:
    """Local filesystem storage backend."""

    def __init__(self, base_dir: str = "uploads"):
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def save(
        self,
        file_obj: BinaryIO,
        upload_id: str,
        filename: str,
        user_id: str | None = None,
        date: str | None = None,
    ) -> str:
        """Save file to local filesystem."""
        if user_id is None:
            user_id = "anonymous"
        if date is None:
            date = datetime.now(timezone.utc).strftime("%Y-%m-%d")

        # Build path: uploads/{user_id}/{date}/{upload_id}/{filename}
        upload_dir = self.base_dir / user_id / date / upload_id
        upload_dir.mkdir(parents=True, exist_ok=True)

        target_path = upload_dir / filename

        # Write file
        file_obj.seek(0)
        with open(target_path, "wb") as out:
            out.write(file_obj.read())

        # Return relative path from base_dir with forward slashes (cross-platform)
        return str(target_path.relative_to(self.base_dir)).replace("\\", "/")

    def get_url(self, path: str) -> str:
        """Get local file path as URL (cross-platform forward slashes)."""
        full_path = (self.base_dir / path).resolve()
        # Ensure forward slashes in URL form
        return f"file:///{full_path.as_posix()}"

    def delete(self, path: str) -> None:
        """Delete file from local filesystem."""
        target = self.base_dir / path
        if target.exists():
            target.unlink()


class S3StorageBackend:
    """S3 storage backend using boto3 (sync)."""

    def __init__(
        self,
        bucket: str,
        region: str = "us-east-1",
        aws_access_key_id: str | None = None,
        aws_secret_access_key: str | None = None,
    ):
        self.bucket = bucket
        self.region = region
        self.aws_access_key_id = aws_access_key_id
        self.aws_secret_access_key = aws_secret_access_key

    def _client(self):
        try:
            import boto3  # type: ignore
        except Exception as e:  # pragma: no cover
            raise RuntimeError(
                "boto3 is required for S3 backend. Install with `uv add boto3`."
            ) from e
        return boto3.client(
            "s3",
            region_name=self.region,
            aws_access_key_id=self.aws_access_key_id,
            aws_secret_access_key=self.aws_secret_access_key,
        )

    def save(
        self,
        file_obj: BinaryIO,
        upload_id: str,
        filename: str,
        user_id: str | None = None,
        date: str | None = None,
    ) -> str:
        """Save file to S3 and return the S3 key."""
        if user_id is None:
            user_id = "anonymous"
        if date is None:
            date = datetime.now(timezone.utc).strftime("%Y-%m-%d")

        # S3 key: {user_id}/{date}/{upload_id}/{filename}
        s3_key = f"{user_id}/{date}/{upload_id}/{filename}"

        client = self._client()
        file_obj.seek(0)
        client.upload_fileobj(file_obj, self.bucket, s3_key)
        return s3_key

    def get_url(self, path: str) -> str:
        """Get S3 URL for the object."""
        return f"https://{self.bucket}.s3.{self.region}.amazonaws.com/{path}"

    def delete(self, path: str) -> None:
        """Delete file from S3."""
        client = self._client()
        client.delete_object(Bucket=self.bucket, Key=path)


def get_storage_backend() -> StorageBackend:
    """Get configured storage backend.

    Note: Settings are cached; tests may modify env. To reflect env changes
    immediately here, bypass the LRU cache.
    """
    # Bypass cache to honor current environment variables in this call
    settings = (
        get_settings.__wrapped__()  # type: ignore[attr-defined]
        if hasattr(get_settings, "__wrapped__")
        else get_settings()
    )

    if (settings.storage_backend or "local").lower() == "s3":
        if not settings.s3_bucket:
            raise ValueError("S3_BUCKET must be set when STORAGE_BACKEND=s3")
        return S3StorageBackend(
            bucket=settings.s3_bucket,
            region=settings.s3_region or "us-east-1",
            aws_access_key_id=settings.aws_access_key_id,
            aws_secret_access_key=settings.aws_secret_access_key,
        )
    else:
        return LocalStorageBackend(base_dir=settings.upload_base_dir)

