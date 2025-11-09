from __future__ import annotations

from typing import Optional
from pydantic import BaseModel


class UploadInitResponse(BaseModel):
    upload_id: str
    filename: str
    status: str = "uploaded"
    message: Optional[str] = None
    storage_path: Optional[str] = None
    url: Optional[str] = None
    metadata_job_id: Optional[str] = None


class UploadSessionInit(BaseModel):
    upload_id: str
    status: str = "init"
    chunk_size: int


class ChunkAckResponse(BaseModel):
    upload_id: str
    index: int
    received_bytes: int
    status: str = "chunk_received"


class ErrorResponse(BaseModel):
    detail: str

