from __future__ import annotations

from typing import Any, Dict, Optional

try:
    import ffmpeg  # type: ignore
except Exception:
    ffmpeg = None  # type: ignore


class FFmpegNotAvailable(RuntimeError):
    pass


def _parse_int(val: Any) -> Optional[int]:
    try:
        return int(val)
    except Exception:
        return None


def _parse_float(val: Any) -> Optional[float]:
    try:
        return float(val)
    except Exception:
        return None


def _parse_fps(s: str | None) -> Optional[float]:
    if not s:
        return None
    try:
        if "/" in s:
            num, den = s.split("/", 1)
            num_f = float(num)
            den_f = float(den)
            return num_f / den_f if den_f else None
        return float(s)
    except Exception:
        return None


def extract_metadata_local(path: str) -> Dict[str, Any]:
    """Probe media file using ffprobe (via ffmpeg-python) and normalize key fields.

    Raises FFmpegNotAvailable if ffmpeg/ffprobe is not importable/available.
    """
    if ffmpeg is None:
        raise FFmpegNotAvailable(
            "ffmpeg-python is not installed or ffprobe not available on PATH"
        )

    info = ffmpeg.probe(path)  # type: ignore[attr-defined]
    fmt = info.get("format", {})
    streams = info.get("streams", []) or []

    video = next((s for s in streams if s.get("codec_type") == "video"), {})
    audio = next((s for s in streams if s.get("codec_type") == "audio"), {})

    result: Dict[str, Any] = {
        "format": {
            "container": fmt.get("format_name"),
            "duration": _parse_float(fmt.get("duration")),
            "size": _parse_int(fmt.get("size")),
            "bit_rate": _parse_int(fmt.get("bit_rate")),
        },
        "video": {
            "codec": video.get("codec_name"),
            "width": _parse_int(video.get("width")),
            "height": _parse_int(video.get("height")),
            "fps": _parse_fps(video.get("r_frame_rate")),
            "bit_rate": _parse_int(video.get("bit_rate")),
            "pix_fmt": video.get("pix_fmt"),
        } if video else None,
        "audio": {
            "codec": audio.get("codec_name"),
            "channels": _parse_int(audio.get("channels")),
            "sample_rate": _parse_int(audio.get("sample_rate")),
            "bit_rate": _parse_int(audio.get("bit_rate")),
        } if audio else None,
    }
    return result

