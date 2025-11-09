from __future__ import annotations

import pytest

from src.utils.ffmpeg_metadata import extract_metadata_local


class DummyFFMPEG:
    @staticmethod
    def probe(path: str):
        return {
            "format": {
                "format_name": "mov,mp4,m4a,3gp,3g2,mj2",
                "duration": "12.345678",
                "size": "1234567",
                "bit_rate": "456000",
            },
            "streams": [
                {
                    "codec_type": "video",
                    "codec_name": "h264",
                    "width": 1920,
                    "height": 1080,
                    "r_frame_rate": "30000/1001",
                    "bit_rate": "4000000",
                    "pix_fmt": "yuv420p",
                },
                {
                    "codec_type": "audio",
                    "codec_name": "aac",
                    "channels": 2,
                    "sample_rate": "48000",
                    "bit_rate": "128000",
                },
            ],
        }


def test_extract_metadata_parsing(monkeypatch):
    import src.utils.ffmpeg_metadata as meta

    # Patch module-level ffmpeg symbol
    monkeypatch.setattr(meta, "ffmpeg", DummyFFMPEG)

    m = extract_metadata_local("/path/to/video.mp4")
    assert m["format"]["container"].startswith("mov,mp4")
    assert abs(m["format"]["duration"] - 12.345678) < 1e-6
    assert m["video"]["codec"] == "h264"
    assert m["video"]["width"] == 1920
    assert m["video"]["height"] == 1080
    assert abs(m["video"]["fps"] - 29.97) < 0.01
    assert m["audio"]["codec"] == "aac"

