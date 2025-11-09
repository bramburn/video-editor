from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Optional

from sqlalchemy import String, Integer, Float, DateTime, JSON
from sqlalchemy.orm import Mapped, mapped_column

from src.db.session import Base


class VideoMetadata(Base):
    __tablename__ = "video_metadata"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    upload_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    storage_path: Mapped[str] = mapped_column(String(1024), nullable=False)

    # Format-level
    container: Mapped[Optional[str]] = mapped_column(String(64))
    duration: Mapped[Optional[float]] = mapped_column(Float)
    size_bytes: Mapped[Optional[int]] = mapped_column(Integer)
    bit_rate: Mapped[Optional[int]] = mapped_column(Integer)

    # Video stream
    v_codec: Mapped[Optional[str]] = mapped_column(String(64))
    v_width: Mapped[Optional[int]] = mapped_column(Integer)
    v_height: Mapped[Optional[int]] = mapped_column(Integer)
    v_fps: Mapped[Optional[float]] = mapped_column(Float)
    v_bit_rate: Mapped[Optional[int]] = mapped_column(Integer)
    v_pix_fmt: Mapped[Optional[str]] = mapped_column(String(32))

    # Audio stream
    a_codec: Mapped[Optional[str]] = mapped_column(String(64))
    a_channels: Mapped[Optional[int]] = mapped_column(Integer)
    a_sample_rate: Mapped[Optional[int]] = mapped_column(Integer)
    a_bit_rate: Mapped[Optional[int]] = mapped_column(Integer)

    # Raw payload for debugging
    raw: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

