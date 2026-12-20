"""FFmpeg and FFprobe binary discovery helpers."""

from __future__ import annotations

import shutil
from pathlib import Path


def find_ffmpeg() -> str | None:
    """Locate ffmpeg on PATH, falling back to imageio-ffmpeg's bundled binary."""
    system_ffmpeg = shutil.which("ffmpeg")
    if system_ffmpeg:
        return system_ffmpeg
    try:
        import imageio_ffmpeg  # type: ignore

        exe = imageio_ffmpeg.get_ffmpeg_exe()
        if exe and Path(exe).exists():
            return exe
    except Exception:
        pass
    return None


def find_ffprobe() -> str | None:
    """Locate ffprobe on PATH or alongside the ffmpeg binary if present."""
    system_ffprobe = shutil.which("ffprobe")
    if system_ffprobe:
        return system_ffprobe
    ffmpeg_bin = find_ffmpeg()
    if ffmpeg_bin:
        candidate = Path(ffmpeg_bin).with_name("ffprobe.exe" if ffmpeg_bin.lower().endswith(".exe") else "ffprobe")
        if candidate.exists():
            return str(candidate)
    return None


def find_fpcalc() -> str | None:
    """Locate Chromaprint's fpcalc CLI if installed."""
    return shutil.which("fpcalc")
