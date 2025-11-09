from __future__ import annotations

from typing import Any, Optional
from pydantic import BaseModel


class JobStatusResponse(BaseModel):
    job_id: str
    state: str
    status: str
    result: Optional[dict[str, Any]] = None
    error: Optional[str] = None
    progress: Optional[float] = None

