"""Module 3: Audio conversion using FFmpeg while strictly preserving original files."""

from __future__ import annotations

import hashlib
import subprocess
from pathlib import Path

from .config import ConversionConfig
from .ffmpeg_utils import find_ffmpeg
from .models import AudioMetadata, ConversionResult


def build_output_path(record: AudioMetadata, processed_dir: Path, cfg: ConversionConfig) -> Path:
    """Build deterministic output path inside `processed_dir` without colliding on duplicate stems."""
    stem = Path(record.file_name).stem
    short_hash = (record.sha256 or hashlib.sha256(record.file_id.encode("utf-8")).hexdigest())[:8]
    ext = cfg.target_format.lstrip(".").lower()
    return (processed_dir / f"{stem}_{short_hash}.{ext}").resolve()


def convert_audio_file(
    record: AudioMetadata,
    processed_dir: str | Path,
    cfg: ConversionConfig,
) -> ConversionResult:
    """Convert one recording to standardized format via FFmpeg without modifying the original."""
    if not cfg.enabled:
        return ConversionResult(
            file_id=record.file_id,
            source_path=record.preserved_path,
            output_path=None,
            status="skipped_disabled",
            target_sample_rate=cfg.target_sample_rate,
            target_channels=cfg.target_channels,
            target_codec=cfg.target_codec,
            message="Conversion disabled in configuration.",
        )

    src = Path(record.preserved_path).resolve()
    orig = Path(record.original_path).resolve()
    out_dir = Path(processed_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    dst = build_output_path(record, out_dir, cfg)

    if cfg.preserve_originals and dst in {src, orig}:
        return ConversionResult(
            file_id=record.file_id,
            source_path=str(src),
            output_path=None,
            status="error",
            target_sample_rate=cfg.target_sample_rate,
            target_channels=cfg.target_channels,
            target_codec=cfg.target_codec,
            message="Refusing to overwrite original audio file.",
        )

    if not src.exists():
        return ConversionResult(
            file_id=record.file_id,
            source_path=str(src),
            output_path=None,
            status="error",
            target_sample_rate=cfg.target_sample_rate,
            target_channels=cfg.target_channels,
            target_codec=cfg.target_codec,
            message=f"Source audio file does not exist: {src}",
        )

    if dst.exists() and not cfg.overwrite:
        return ConversionResult(
            file_id=record.file_id,
            source_path=str(src),
            output_path=str(dst),
            status="skipped_exists",
            target_sample_rate=cfg.target_sample_rate,
            target_channels=cfg.target_channels,
            target_codec=cfg.target_codec,
            ffmpeg_binary=find_ffmpeg(),
            message="Converted file already exists (overwrite=false).",
        )

    ffmpeg_bin = find_ffmpeg()
    if not ffmpeg_bin:
        return ConversionResult(
            file_id=record.file_id,
            source_path=str(src),
            output_path=None,
            status="missing_dependency",
            target_sample_rate=cfg.target_sample_rate,
            target_channels=cfg.target_channels,
            target_codec=cfg.target_codec,
            message="FFmpeg binary not found on PATH and imageio-ffmpeg is unavailable.",
        )

    cmd = [
        ffmpeg_bin,
        "-hide_banner",
        "-loglevel",
        "error",
        "-y" if cfg.overwrite else "-n",
        "-i",
        str(src),
        "-vn",
        "-acodec",
        cfg.target_codec,
        "-ar",
        str(cfg.target_sample_rate),
        "-ac",
        str(cfg.target_channels),
        str(dst),
    ]

    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, check=False, timeout=300)
    except Exception as exc:
        return ConversionResult(
            file_id=record.file_id,
            source_path=str(src),
            output_path=None,
            status="error",
            target_sample_rate=cfg.target_sample_rate,
            target_channels=cfg.target_channels,
            target_codec=cfg.target_codec,
            ffmpeg_binary=ffmpeg_bin,
            message=f"FFmpeg execution failed: {exc}",
        )

    if proc.returncode != 0 or not dst.exists():
        return ConversionResult(
            file_id=record.file_id,
            source_path=str(src),
            output_path=None,
            status="error",
            target_sample_rate=cfg.target_sample_rate,
            target_channels=cfg.target_channels,
            target_codec=cfg.target_codec,
            ffmpeg_binary=ffmpeg_bin,
            message=(proc.stderr or "FFmpeg returned non-zero exit code.").strip(),
        )

    return ConversionResult(
        file_id=record.file_id,
        source_path=str(src),
        output_path=str(dst),
        status="converted",
        target_sample_rate=cfg.target_sample_rate,
        target_channels=cfg.target_channels,
        target_codec=cfg.target_codec,
        ffmpeg_binary=ffmpeg_bin,
        message="Converted successfully.",
    )
