"""Module 1: Audio ingestion, original preservation, metadata extraction, and provenance tracking."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import stat
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import soundfile as sf

from .config import IngestionConfig, PipelineConfig
from .ffmpeg_utils import find_ffprobe
from .models import AudioMetadata, ProvenanceInfo, to_plain_dict

try:
    from mutagen import File as MutagenFile  # type: ignore
except ImportError:  # pragma: no cover
    MutagenFile = None


CHUNK_SIZE = 1024 * 1024  # 1 MiB


def compute_sha256(file_path: Path) -> str:
    """Compute SHA-256 hex digest of a file without loading it fully into memory."""
    hasher = hashlib.sha256()
    with file_path.open("rb") as f:
        while True:
            chunk = f.read(CHUNK_SIZE)
            if not chunk:
                break
            hasher.update(chunk)
    return hasher.hexdigest()


def make_file_id(file_path: Path, root_dir: Path | None = None) -> str:
    """Generate a stable, collision-resistant ID derived from relative path or filename."""
    if root_dir is not None:
        try:
            rel = file_path.resolve().relative_to(root_dir.resolve())
            return str(rel).replace("\\", "/")
        except ValueError:
            pass
    return file_path.name


def _normalize_subtype_to_bit_depth(subtype: str | None) -> int | None:
    if not subtype:
        return None
    mapping = {
        "PCM_U8": 8,
        "PCM_S8": 8,
        "PCM_16": 16,
        "PCM_24": 24,
        "PCM_32": 32,
        "FLOAT": 32,
        "DOUBLE": 64,
    }
    return mapping.get(subtype.upper())


def _normalize_codec_from_soundfile(fmt: str | None, subtype: str | None) -> str | None:
    fmt_u = (fmt or "").upper()
    sub_u = (subtype or "").upper()
    if fmt_u == "FLAC":
        return "flac"
    if fmt_u in {"MP3", "MPEG"}:
        return "mp3"
    if fmt_u == "WAV":
        wav_map = {
            "PCM_U8": "pcm_u8",
            "PCM_S8": "pcm_s8",
            "PCM_16": "pcm_s16le",
            "PCM_24": "pcm_s24le",
            "PCM_32": "pcm_s32le",
            "FLOAT": "pcm_f32le",
            "DOUBLE": "pcm_f64le",
        }
        return wav_map.get(sub_u, sub_u.lower() if sub_u else None)
    return fmt_u.lower() or None


def _probe_with_ffprobe(file_path: Path, ffprobe_bin: str) -> dict[str, Any] | None:
    cmd = [
        ffprobe_bin,
        "-v",
        "error",
        "-print_format",
        "json",
        "-show_format",
        "-show_streams",
        str(file_path),
    ]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, check=False, timeout=30)
    except Exception:
        return None
    if proc.returncode != 0 or not proc.stdout.strip():
        return None
    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError:
        return None

    streams = data.get("streams") or []
    audio_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)
    if audio_stream is None:
        return None
    fmt = data.get("format") or {}

    duration_val = audio_stream.get("duration") or fmt.get("duration")
    bit_depth = audio_stream.get("bits_per_raw_sample") or audio_stream.get("bits_per_sample")
    try:
        bit_depth_int = int(bit_depth) if bit_depth and int(bit_depth) > 0 else None
    except (TypeError, ValueError):
        bit_depth_int = None

    bitrate_val = audio_stream.get("bit_rate") or fmt.get("bit_rate")
    tags = {}
    for src_tags in (fmt.get("tags") or {}, audio_stream.get("tags") or {}):
        for k, v in src_tags.items():
            tags[str(k)] = str(v)

    return {
        "duration_sec": float(duration_val) if duration_val is not None else None,
        "sample_rate_hz": int(audio_stream["sample_rate"]) if audio_stream.get("sample_rate") else None,
        "bit_depth": bit_depth_int,
        "channels": int(audio_stream["channels"]) if audio_stream.get("channels") else None,
        "codec": audio_stream.get("codec_name"),
        "container_format": fmt.get("format_name"),
        "bitrate_bps": int(bitrate_val) if bitrate_val is not None else None,
        "tags": tags,
        "metadata_source": "ffprobe",
    }


def _probe_with_soundfile_and_mutagen(file_path: Path) -> dict[str, Any]:
    result: dict[str, Any] = {
        "duration_sec": None,
        "sample_rate_hz": None,
        "bit_depth": None,
        "channels": None,
        "codec": None,
        "container_format": file_path.suffix.lstrip(".").lower() or None,
        "bitrate_bps": None,
        "tags": {},
        "metadata_source": "none",
    }
    sources: list[str] = []

    try:
        info = sf.info(str(file_path))
        result["duration_sec"] = float(info.duration)
        result["sample_rate_hz"] = int(info.samplerate)
        result["channels"] = int(info.channels)
        result["bit_depth"] = _normalize_subtype_to_bit_depth(info.subtype)
        result["codec"] = _normalize_codec_from_soundfile(info.format, info.subtype)
        result["container_format"] = (info.format or "").lower() or result["container_format"]
        sources.append("soundfile")
    except Exception:
        pass

    if MutagenFile is not None:
        try:
            mf = MutagenFile(str(file_path))
            if mf is not None:
                info = getattr(mf, "info", None)
                if info is not None:
                    if result["duration_sec"] is None and getattr(info, "length", None) is not None:
                        result["duration_sec"] = float(info.length)
                    if result["sample_rate_hz"] is None and getattr(info, "sample_rate", None) is not None:
                        result["sample_rate_hz"] = int(info.sample_rate)
                    if result["channels"] is None and getattr(info, "channels", None) is not None:
                        result["channels"] = int(info.channels)
                    if result["bit_depth"] is None and getattr(info, "bits_per_sample", None):
                        result["bit_depth"] = int(info.bits_per_sample)
                    if result["bitrate_bps"] is None and getattr(info, "bitrate", None):
                        result["bitrate_bps"] = int(info.bitrate)
                    if result["codec"] is None and file_path.suffix.lower() == ".mp3":
                        result["codec"] = "mp3"
                if getattr(mf, "tags", None):
                    for k, v in mf.tags.items():
                        result["tags"][str(k)] = str(v)
                sources.append("mutagen")
        except Exception:
            pass

    if sources:
        result["metadata_source"] = "+".join(sources)
    return result


def load_provenance_registry(provenance_path: str | Path | None) -> dict[str, ProvenanceInfo]:
    """Load verified/pending provenance records from JSON if available.

    Missing entries strictly default to unverified status in `ingest_file`.
    """
    if not provenance_path:
        return {}
    path = Path(provenance_path)
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as f:
        payload = json.load(f)
    raw_records = payload.get("records", payload) if isinstance(payload, dict) else {}
    registry: dict[str, ProvenanceInfo] = {}
    valid_fields = set(ProvenanceInfo.__dataclass_fields__.keys())
    for key, val in raw_records.items():
        if not isinstance(val, dict):
            continue
        filtered = {k: v for k, v in val.items() if k in valid_fields}
        registry[str(key)] = ProvenanceInfo(**filtered)
    return registry


def preserve_original(src: Path, dest_dir: Path, set_readonly: bool = True) -> Path:
    """Copy an original recording into `dest_dir` without modifying the source file.

    Refuses to overwrite an existing destination file with different SHA-256 content.
    """
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / src.name
    if src.resolve() == dest.resolve():
        return src.resolve()
    if dest.exists():
        src_hash = compute_sha256(src)
        dest_hash = compute_sha256(dest)
        if src_hash == dest_hash:
            return dest.resolve()
        # Preserve both files by appending short hash suffix
        dest = dest_dir / f"{src.stem}_{src_hash[:12]}{src.suffix}"
        if dest.exists():
            return dest.resolve()
    shutil.copy2(src, dest)
    if set_readonly:
        try:
            current_mode = os.stat(dest).st_mode
            os.chmod(dest, current_mode & ~stat.S_IWRITE)
        except OSError:
            pass
    return dest.resolve()


def discover_audio_files(input_dir: str | Path, supported_extensions: list[str]) -> list[Path]:
    """Recursively discover audio files matching supported extensions (sorted deterministically)."""
    root = Path(input_dir)
    if not root.exists():
        raise FileNotFoundError(f"Input directory does not exist: {root}")
    exts = {e.lower() if e.startswith(".") else f".{e.lower()}" for e in supported_extensions}
    if root.is_file():
        return [root.resolve()] if root.suffix.lower() in exts else []
    files = [p.resolve() for p in root.rglob("*") if p.is_file() and p.suffix.lower() in exts]
    return sorted(files, key=lambda p: str(p).lower())


def ingest_file(
    file_path: str | Path,
    cfg: IngestionConfig,
    raw_audio_dir: Path | None = None,
    provenance_registry: dict[str, ProvenanceInfo] | None = None,
    root_dir: Path | None = None,
) -> AudioMetadata:
    """Ingest one audio file: hash, optionally preserve copy, extract metadata & provenance."""
    src = Path(file_path).resolve()
    file_id = make_file_id(src, root_dir=root_dir)
    ingested_at = datetime.now(timezone.utc).isoformat()

    if not src.exists():
        return AudioMetadata(
            file_id=file_id,
            file_name=src.name,
            original_path=str(src),
            preserved_path=str(src),
            extension=src.suffix.lower(),
            file_size_bytes=0,
            sha256="",
            ingested_at=ingested_at,
            error=f"File not found: {src}",
        )

    sha256 = compute_sha256(src)
    size_bytes = src.stat().st_size

    preserved_path = src
    if cfg.copy_to_raw and raw_audio_dir is not None:
        preserved_path = preserve_original(src, raw_audio_dir, set_readonly=cfg.set_readonly_on_copy)

    probed: dict[str, Any] | None = None
    if cfg.use_ffprobe:
        ffprobe_bin = find_ffprobe()
        if ffprobe_bin:
            probed = _probe_with_ffprobe(preserved_path, ffprobe_bin)
    if probed is None:
        probed = _probe_with_soundfile_and_mutagen(preserved_path)

    # Provenance lookup order: file_id, file_name, sha256. Default stays unverified.
    prov = ProvenanceInfo(license=cfg.default_license)
    if provenance_registry:
        if file_id in provenance_registry:
            prov = provenance_registry[file_id]
        elif src.name in provenance_registry:
            prov = provenance_registry[src.name]
        elif sha256 in provenance_registry:
            prov = provenance_registry[sha256]

    error = None
    if probed["metadata_source"] == "none" or probed["sample_rate_hz"] is None:
        error = "Failed to extract audio metadata with available decoders."

    # Backfill container/bitrate/tags from mutagen if ffprobe didn't run and soundfile lacked bit_depth
    return AudioMetadata(
        file_id=file_id,
        file_name=src.name,
        original_path=str(src),
        preserved_path=str(preserved_path),
        extension=src.suffix.lower(),
        file_size_bytes=size_bytes,
        sha256=sha256,
        duration_sec=probed["duration_sec"],
        sample_rate_hz=probed["sample_rate_hz"],
        bit_depth=probed["bit_depth"],
        channels=probed["channels"],
        codec=probed["codec"],
        container_format=probed["container_format"],
        bitrate_bps=probed["bitrate_bps"],
        metadata_source=probed["metadata_source"],
        tags=probed["tags"],
        ingested_at=ingested_at,
        provenance=prov,
        error=error,
    )


def ingest_dataset(
    input_dir: str | Path,
    pipeline_cfg: PipelineConfig,
    base_dir: Path | None = None,
) -> list[AudioMetadata]:
    """Ingest all supported recordings under `input_dir` and write the manifest JSON."""
    raw_dir = pipeline_cfg.resolve_path(pipeline_cfg.paths.raw_audio_dir, base_dir)
    prov_path = pipeline_cfg.resolve_path(pipeline_cfg.paths.provenance_file, base_dir)
    manifest_path = pipeline_cfg.resolve_path(pipeline_cfg.paths.manifest_file, base_dir)

    registry = load_provenance_registry(prov_path)
    root = Path(input_dir).resolve()
    files = discover_audio_files(root, pipeline_cfg.ingestion.supported_extensions)
    root_for_id = root if root.is_dir() else root.parent

    records = [
        ingest_file(
            fp,
            cfg=pipeline_cfg.ingestion,
            raw_audio_dir=raw_dir,
            provenance_registry=registry,
            root_dir=root_for_id,
        )
        for fp in files
    ]

    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    with manifest_path.open("w", encoding="utf-8") as f:
        json.dump(
            {
                "generated_at": datetime.now(timezone.utc).isoformat(),
                "input_dir": str(root),
                "total_files": len(records),
                "records": [to_plain_dict(r) for r in records],
            },
            f,
            indent=2,
            ensure_ascii=False,
        )
    return records
