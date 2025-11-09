from __future__ import annotations

"""File validation helpers (Task 1.2: magic-bytes + size checks).
"""
from pathlib import Path
from typing import Set, BinaryIO

ALLOWED_EXTENSIONS: Set[str] = {".mp4", ".mov", ".avi"}
ALLOWED_MIME_TYPES: Set[str] = {"video/mp4", "video/quicktime", "video/x-msvideo"}

# 2GB max upload size
MAX_UPLOAD_SIZE_BYTES: int = 2 * 1024 * 1024 * 1024

# Magic byte signatures for video formats
# MP4/MOV: starts with ftyp box (offset 4-8)
# AVI: starts with RIFF....AVI
MAGIC_BYTES_MP4_MOV = {
    b"ftypisom",  # MP4 ISO base
    b"ftypmp42",  # MP4 v2
    b"ftypMSNV",  # Sony PSP
    b"ftypqt  ",  # QuickTime MOV
}
MAGIC_BYTES_AVI = b"RIFF"


def validate_filename_and_type(filename: str, content_type: str) -> None:
    """Validate file extension and MIME type. Raise ValueError on failure."""
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError(f"File extension '{ext}' not allowed. Allowed: {ALLOWED_EXTENSIONS}")
    if content_type not in ALLOWED_MIME_TYPES:
        raise ValueError(f"MIME type '{content_type}' not allowed. Allowed: {ALLOWED_MIME_TYPES}")


def validate_file_size(size_bytes: int) -> None:
    """Validate file size is within limit. Raise ValueError on failure."""
    if size_bytes > MAX_UPLOAD_SIZE_BYTES:
        max_gb = MAX_UPLOAD_SIZE_BYTES / (1024 ** 3)
        actual_gb = size_bytes / (1024 ** 3)
        raise ValueError(f"File size {actual_gb:.2f}GB exceeds maximum {max_gb:.0f}GB")
    if size_bytes <= 0:
        raise ValueError("File size must be greater than 0")


def validate_magic_bytes(file_obj: BinaryIO, filename: str) -> None:
    """Validate file magic bytes match expected video format. Raise ValueError on failure.

    Reads first 12 bytes to check:
    - MP4/MOV: bytes 4-12 should contain 'ftyp' signature
    - AVI: bytes 0-4 should be 'RIFF'
    """
    ext = Path(filename).suffix.lower()

    # Read first 12 bytes
    file_obj.seek(0)
    header = file_obj.read(12)
    file_obj.seek(0)  # Reset for subsequent reads

    if len(header) < 12:
        raise ValueError(f"File too small to validate (< 12 bytes)")

    if ext in {".mp4", ".mov"}:
        # Check bytes 4-12 for ftyp signature
        ftyp_section = header[4:12]
        if not any(ftyp_section.startswith(sig) for sig in MAGIC_BYTES_MP4_MOV):
            raise ValueError(f"File does not appear to be a valid MP4/MOV (invalid magic bytes)")

    elif ext == ".avi":
        # Check bytes 0-4 for RIFF and bytes 8-12 for AVI
        if not header.startswith(MAGIC_BYTES_AVI):
            raise ValueError(f"File does not appear to be a valid AVI (invalid RIFF header)")
        if header[8:11] != b"AVI":
            raise ValueError(f"File does not appear to be a valid AVI (missing AVI marker)")

    else:
        raise ValueError(f"Unsupported extension for magic byte validation: {ext}")

