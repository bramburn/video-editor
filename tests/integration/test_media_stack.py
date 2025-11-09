from __future__ import annotations

import os
import shutil
import tempfile

import pytest


def test_moviepy_write_color_clip_or_skip():
    if shutil.which("ffmpeg") is None:
        pytest.skip("ffmpeg binary not available")
    try:
        import moviepy.editor as mpy  # type: ignore
    except Exception:
        pytest.skip("moviepy not installed")
    clip = mpy.ColorClip(size=(16, 16), color=(255, 0, 0), duration=1)
    out = tempfile.NamedTemporaryFile(suffix=".mp4", delete=False).name
    try:
        clip.write_videofile(out, fps=1, logger=None)
        assert os.path.exists(out)
        assert os.path.getsize(out) > 0
    finally:
        clip.close()
        try:
            os.remove(out)
        except OSError:
            pass


def test_ffmpeg_python_import_and_probe_or_skip():
    try:
        import ffmpeg  # type: ignore
    except Exception:
        pytest.skip("ffmpeg-python not installed")
    if shutil.which("ffmpeg") is None:
        pytest.skip("ffmpeg binary not available")
    # Ensure we can construct a simple command
    stream = ffmpeg.input("color=c=black:s=16x16:d=1", f="lavfi")
    stream = ffmpeg.output(stream, "-", f="null")
    assert isinstance(stream, ffmpeg.nodes.OutputStream)


def test_librosa_basic_feature():
    try:
        import numpy as np
        import librosa  # type: ignore
    except Exception:
        pytest.skip("librosa not installed")
    y = np.zeros(22050, dtype=float)
    rms = librosa.feature.rms(y=y)
    assert rms.shape[1] > 0

