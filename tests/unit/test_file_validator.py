from __future__ import annotations

"""Unit tests for file validation (Task 1.2)."""
import pytest
from io import BytesIO

from src.utils.file_validator import (
    validate_filename_and_type,
    validate_file_size,
    validate_magic_bytes,
    MAX_UPLOAD_SIZE_BYTES,
)


class TestFilenameAndType:
    def test_valid_mp4(self):
        validate_filename_and_type("video.mp4", "video/mp4")

    def test_valid_mov(self):
        validate_filename_and_type("video.mov", "video/quicktime")

    def test_valid_avi(self):
        validate_filename_and_type("video.avi", "video/x-msvideo")

    def test_invalid_extension(self):
        with pytest.raises(ValueError, match="not allowed"):
            validate_filename_and_type("video.mkv", "video/x-matroska")

    def test_invalid_mime(self):
        with pytest.raises(ValueError, match="not allowed"):
            validate_filename_and_type("video.mp4", "video/webm")

    def test_case_insensitive_extension(self):
        validate_filename_and_type("VIDEO.MP4", "video/mp4")


class TestFileSize:
    def test_valid_size(self):
        validate_file_size(1024 * 1024)  # 1MB

    def test_max_size(self):
        validate_file_size(MAX_UPLOAD_SIZE_BYTES)

    def test_exceeds_max_size(self):
        with pytest.raises(ValueError, match="exceeds maximum"):
            validate_file_size(MAX_UPLOAD_SIZE_BYTES + 1)

    def test_zero_size(self):
        with pytest.raises(ValueError, match="greater than 0"):
            validate_file_size(0)

    def test_negative_size(self):
        with pytest.raises(ValueError, match="greater than 0"):
            validate_file_size(-100)


class TestMagicBytes:
    def test_valid_mp4_isom(self):
        # Minimal valid MP4: ftyp box with 'isom' brand
        data = b"\x00\x00\x00\x18" + b"ftypisom" + b"\x00\x00\x00\x00"
        file_obj = BytesIO(data)
        validate_magic_bytes(file_obj, "video.mp4")

    def test_valid_mp4_mp42(self):
        data = b"\x00\x00\x00\x18" + b"ftypmp42" + b"\x00\x00\x00\x00"
        file_obj = BytesIO(data)
        validate_magic_bytes(file_obj, "video.mp4")

    def test_valid_mov_qt(self):
        data = b"\x00\x00\x00\x18" + b"ftypqt  " + b"\x00\x00\x00\x00"
        file_obj = BytesIO(data)
        validate_magic_bytes(file_obj, "video.mov")

    def test_valid_avi(self):
        # AVI: RIFF....AVI
        data = b"RIFF" + b"\x00\x00\x00\x00" + b"AVI " + b"\x00" * 100
        file_obj = BytesIO(data)
        validate_magic_bytes(file_obj, "video.avi")

    def test_invalid_mp4_magic(self):
        data = b"\x00\x00\x00\x18" + b"notvalid" + b"\x00\x00\x00\x00"
        file_obj = BytesIO(data)
        with pytest.raises(ValueError, match="invalid magic bytes"):
            validate_magic_bytes(file_obj, "video.mp4")

    def test_invalid_avi_riff(self):
        data = b"JUNK" + b"\x00\x00\x00\x00" + b"AVI " + b"\x00" * 100
        file_obj = BytesIO(data)
        with pytest.raises(ValueError, match="invalid RIFF header"):
            validate_magic_bytes(file_obj, "video.avi")

    def test_invalid_avi_marker(self):
        data = b"RIFF" + b"\x00\x00\x00\x00" + b"WAV " + b"\x00" * 100
        file_obj = BytesIO(data)
        with pytest.raises(ValueError, match="missing AVI marker"):
            validate_magic_bytes(file_obj, "video.avi")

    def test_file_too_small(self):
        data = b"short"
        file_obj = BytesIO(data)
        with pytest.raises(ValueError, match="too small"):
            validate_magic_bytes(file_obj, "video.mp4")

    def test_unsupported_extension(self):
        data = b"\x00" * 20
        file_obj = BytesIO(data)
        with pytest.raises(ValueError, match="Unsupported extension"):
            validate_magic_bytes(file_obj, "video.mkv")

    def test_file_position_reset(self):
        """Ensure file position is reset to 0 after validation."""
        data = b"\x00\x00\x00\x18" + b"ftypisom" + b"\x00\x00\x00\x00"
        file_obj = BytesIO(data)
        validate_magic_bytes(file_obj, "video.mp4")
        assert file_obj.tell() == 0, "File position should be reset to 0"

