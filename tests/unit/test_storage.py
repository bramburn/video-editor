from __future__ import annotations

"""Unit tests for storage backends (Task 1.3)."""
import pytest
from io import BytesIO
from pathlib import Path
import tempfile
import shutil

from src.utils.storage import LocalStorageBackend, S3StorageBackend, get_storage_backend


class TestLocalStorageBackend:
    @pytest.fixture
    def temp_dir(self):
        """Create temporary directory for tests."""
        temp = tempfile.mkdtemp()
        yield temp
        shutil.rmtree(temp, ignore_errors=True)

    @pytest.fixture
    def backend(self, temp_dir):
        """Create local storage backend with temp directory."""
        return LocalStorageBackend(base_dir=temp_dir)

    def test_save_with_defaults(self, backend, temp_dir):
        """Test saving file with default user_id and date."""
        file_obj = BytesIO(b"test content")
        path = backend.save(file_obj, "upload123", "test.mp4")

        # Path should be: anonymous/{date}/upload123/test.mp4
        assert "anonymous" in path
        assert "upload123" in path
        assert "test.mp4" in path

        # File should exist
        full_path = Path(temp_dir) / path
        assert full_path.exists()
        assert full_path.read_bytes() == b"test content"

    def test_save_with_user_and_date(self, backend, temp_dir):
        """Test saving file with explicit user_id and date."""
        file_obj = BytesIO(b"user content")
        path = backend.save(
            file_obj,
            "upload456",
            "video.mov",
            user_id="user123",
            date="2025-01-15",
        )

        # Path should be: user123/2025-01-15/upload456/video.mov
        assert path == "user123/2025-01-15/upload456/video.mov"

        full_path = Path(temp_dir) / path
        assert full_path.exists()
        assert full_path.read_bytes() == b"user content"

    def test_get_url(self, backend):
        """Test URL generation for local files."""
        url = backend.get_url("user123/2025-01-15/upload456/video.mov")
        assert url.startswith("file://")
        assert "user123/2025-01-15/upload456/video.mov" in url

    def test_delete(self, backend, temp_dir):
        """Test file deletion."""
        file_obj = BytesIO(b"delete me")
        path = backend.save(file_obj, "upload789", "delete.avi")

        full_path = Path(temp_dir) / path
        assert full_path.exists()

        backend.delete(path)
        assert not full_path.exists()

    def test_delete_nonexistent(self, backend):
        """Test deleting non-existent file doesn't raise error."""
        backend.delete("nonexistent/path/file.mp4")  # Should not raise

    def test_file_position_reset(self, backend, temp_dir):
        """Test that file position is reset before reading."""
        file_obj = BytesIO(b"position test")
        file_obj.read(5)  # Move position to middle
        assert file_obj.tell() == 5

        path = backend.save(file_obj, "upload999", "position.mp4")

        # File should be saved completely, not from position 5
        full = Path(temp_dir) / path
        assert full.exists()
        assert full.read_bytes() == b"position test"


class TestS3StorageBackend:
    def test_s3_save_and_delete_calls_client(self, monkeypatch):
        """Test S3 backend save/delete without real AWS by mocking client."""
        calls = {"uploaded": [], "deleted": []}

        class FakeClient:
            def upload_fileobj(self, fileobj, bucket, key):
                # Consume some bytes to ensure file is at position 0
                pos0 = fileobj.tell()
                data = fileobj.read()
                calls["uploaded"].append((bucket, key, len(data), pos0))

            def delete_object(self, Bucket, Key):
                calls["deleted"].append((Bucket, Key))

        backend = S3StorageBackend(bucket="my-bucket", region="eu-west-2")
        monkeypatch.setattr(backend, "_client", lambda: FakeClient())

        key = backend.save(BytesIO(b"s3 content"), "up1", "video.mp4", user_id="u", date="2025-01-01")
        assert key == "u/2025-01-01/up1/video.mp4"
        assert calls["uploaded"] == [("my-bucket", key, len(b"s3 content"), 0)]

        backend.delete(key)
        assert calls["deleted"] == [("my-bucket", key)]

    def test_s3_get_url(self):
        """Test S3 URL generation."""
        backend = S3StorageBackend(bucket="my-bucket", region="eu-west-1")
        url = backend.get_url("user123/2025-01-15/upload456/video.mov")
        assert url == "https://my-bucket.s3.eu-west-1.amazonaws.com/user123/2025-01-15/upload456/video.mov"


class TestGetStorageBackend:
    def test_get_local_backend(self, monkeypatch):
        """Test getting local storage backend from settings."""
        monkeypatch.setenv("STORAGE_BACKEND", "local")
        monkeypatch.setenv("UPLOAD_BASE_DIR", "test_uploads")

        backend = get_storage_backend()
        assert isinstance(backend, LocalStorageBackend)
        assert backend.base_dir == Path("test_uploads")

    def test_get_s3_backend_missing_bucket(self, monkeypatch):
        """Test that S3 backend requires bucket configuration."""
        monkeypatch.setenv("STORAGE_BACKEND", "s3")
        monkeypatch.delenv("S3_BUCKET", raising=False)

        with pytest.raises(ValueError, match="S3_BUCKET must be set"):
            get_storage_backend()

    def test_get_s3_backend_with_config(self, monkeypatch):
        """Test getting S3 backend with proper configuration."""
        monkeypatch.setenv("STORAGE_BACKEND", "s3")
        monkeypatch.setenv("S3_BUCKET", "my-video-bucket")
        monkeypatch.setenv("S3_REGION", "ap-southeast-1")

        backend = get_storage_backend()
        assert isinstance(backend, S3StorageBackend)
        assert backend.bucket == "my-video-bucket"
        assert backend.region == "ap-southeast-1"

