"""Module 2: Audio quality validation (format, clipping, noise floor/SNR, silence)."""

from __future__ import annotations

import math
from pathlib import Path

import librosa
import numpy as np
import soundfile as sf

from .config import QualityConfig
from .models import AudioMetadata, QualityCheck, QualityMetrics, QualityResult, SilenceSegment

EPS = 1e-12


def _amp_to_dbfs(value: float) -> float:
    return float(20.0 * math.log10(max(abs(value), EPS)))


def _load_audio_float(file_path: Path) -> tuple[np.ndarray, int]:
    """Load audio preserving native sample rate and channels as float32 in [-1, 1]."""
    try:
        audio, sr = sf.read(str(file_path), dtype="float32", always_2d=True)
        # shape: (samples, channels)
        return audio, int(sr)
    except Exception:
        audio_mono, sr = librosa.load(str(file_path), sr=None, mono=False)
        if audio_mono.ndim == 1:
            audio_2d = audio_mono[:, np.newaxis]
        else:
            audio_2d = audio_mono.T
        return audio_2d.astype(np.float32, copy=False), int(sr)


def detect_silence_segments(
    mono: np.ndarray,
    sr: int,
    silence_db_threshold: float,
    min_silence_duration_sec: float,
    frame_ms: float = 25.0,
    hop_ms: float = 10.0,
) -> tuple[list[SilenceSegment], float]:
    """Detect silence intervals and total silence ratio from frame RMS energy."""
    if mono.size == 0 or sr <= 0:
        return [], 1.0

    frame_len = max(1, int(sr * frame_ms / 1000.0))
    hop_len = max(1, int(sr * hop_ms / 1000.0))
    if mono.size < frame_len:
        rms = float(np.sqrt(np.mean(np.square(mono))))
        db = _amp_to_dbfs(rms)
        if db <= silence_db_threshold:
            dur = mono.size / sr
            segs = [SilenceSegment(0.0, round(dur, 4), round(dur, 4))] if dur >= min_silence_duration_sec else []
            return segs, 1.0
        return [], 0.0

    frames = librosa.util.frame(mono, frame_length=frame_len, hop_length=hop_len)
    frame_rms = np.sqrt(np.mean(np.square(frames), axis=0))
    frame_db = 20.0 * np.log10(np.maximum(frame_rms, EPS))
    is_silent = frame_db <= silence_db_threshold
    silence_ratio = float(np.mean(is_silent))

    segments: list[SilenceSegment] = []
    start_idx: int | None = None
    total_dur = mono.size / sr

    for idx, silent in enumerate(is_silent):
        if silent and start_idx is None:
            start_idx = idx
        elif not silent and start_idx is not None:
            start_t = (start_idx * hop_len) / sr
            end_t = min((idx * hop_len + frame_len) / sr, total_dur)
            dur = end_t - start_t
            if dur >= min_silence_duration_sec:
                segments.append(SilenceSegment(round(start_t, 4), round(end_t, 4), round(dur, 4)))
            start_idx = None

    if start_idx is not None:
        start_t = (start_idx * hop_len) / sr
        end_t = total_dur
        dur = end_t - start_t
        if dur >= min_silence_duration_sec:
            segments.append(SilenceSegment(round(start_t, 4), round(end_t, 4), round(dur, 4)))

    return segments, round(silence_ratio, 6)


def estimate_noise_and_snr(
    mono: np.ndarray,
    sr: int,
    frame_ms: float = 25.0,
    hop_ms: float = 10.0,
) -> tuple[float, float, float]:
    """Estimate background noise floor, active signal level (dBFS), and SNR (dB).

    Uses 10th-percentile frame energy for the noise floor and 90th-percentile
    frame energy for active speech level.
    """
    if mono.size == 0 or sr <= 0:
        return -120.0, -120.0, 0.0
    frame_len = max(1, int(sr * frame_ms / 1000.0))
    hop_len = max(1, int(sr * hop_ms / 1000.0))
    if mono.size < frame_len:
        level_db = _amp_to_dbfs(float(np.sqrt(np.mean(np.square(mono)))))
        return level_db, level_db, 0.0

    frames = librosa.util.frame(mono, frame_length=frame_len, hop_length=hop_len)
    frame_rms = np.sqrt(np.mean(np.square(frames), axis=0))
    frame_db = 20.0 * np.log10(np.maximum(frame_rms, EPS))

    noise_floor_db = float(np.percentile(frame_db, 10))
    signal_db = float(np.percentile(frame_db, 90))
    snr_db = max(0.0, signal_db - noise_floor_db)
    return round(noise_floor_db, 3), round(signal_db, 3), round(snr_db, 3)


def validate_audio_quality(record: AudioMetadata, cfg: QualityConfig) -> QualityResult:
    """Validate technical and acoustic quality metrics for one ingested recording."""
    audio_path = Path(record.preserved_path)
    if not audio_path.exists():
        return QualityResult(
            file_id=record.file_id,
            status="error",
            error=f"Audio file not found: {audio_path}",
        )

    try:
        audio_2d, sr = _load_audio_float(audio_path)
    except Exception as exc:
        return QualityResult(
            file_id=record.file_id,
            status="error",
            error=f"Failed to decode audio for quality analysis: {exc}",
        )

    if audio_2d.size == 0:
        return QualityResult(
            file_id=record.file_id,
            status="rejected",
            issues=["Audio file contains zero samples."],
            checks=[QualityCheck("non_empty", "fail", 0, ">0", "Audio file is empty.")],
        )

    num_samples, channels = audio_2d.shape
    duration_sec = record.duration_sec if record.duration_sec is not None else num_samples / sr
    mono = np.mean(audio_2d, axis=1)

    # Audio integrity check: NaN/Inf samples and header-vs-decoded duration mismatch
    non_finite_count = int(np.sum(~np.isfinite(audio_2d)))
    decoded_duration_sec = num_samples / sr if sr > 0 else 0.0
    header_dur_diff = (
        abs(record.duration_sec - decoded_duration_sec) if record.duration_sec is not None else 0.0
    )

    abs_audio = np.abs(audio_2d)
    peak_amp = float(np.max(abs_audio))
    rms_val = float(np.sqrt(np.mean(np.square(audio_2d))))
    clipped_samples = int(np.sum(abs_audio >= cfg.clipping_threshold))
    total_samples = int(audio_2d.size)
    clipping_ratio = clipped_samples / total_samples if total_samples > 0 else 0.0
    dc_offset = float(np.mean(mono))

    noise_floor_db, signal_level_db, snr_db = estimate_noise_and_snr(
        mono, sr, frame_ms=cfg.analysis_frame_ms, hop_ms=cfg.analysis_hop_ms
    )
    silence_segments, silence_ratio = detect_silence_segments(
        mono,
        sr,
        silence_db_threshold=cfg.silence_db_threshold,
        min_silence_duration_sec=cfg.min_silence_duration_sec,
        frame_ms=cfg.analysis_frame_ms,
        hop_ms=cfg.analysis_hop_ms,
    )

    sample_rate = record.sample_rate_hz or sr
    bit_depth = record.bit_depth
    codec = (record.codec or "").lower() or None

    metrics = QualityMetrics(
        duration_sec=round(float(duration_sec), 4),
        sample_rate_hz=int(sample_rate),
        bit_depth=bit_depth,
        channels=int(record.channels or channels),
        codec=codec,
        peak_amplitude=round(peak_amp, 6),
        peak_dbfs=round(_amp_to_dbfs(peak_amp), 3),
        rms_dbfs=round(_amp_to_dbfs(rms_val), 3),
        clipped_samples=clipped_samples,
        total_samples=total_samples,
        clipping_ratio=round(clipping_ratio, 6),
        noise_floor_dbfs=noise_floor_db,
        signal_level_dbfs=signal_level_db,
        snr_db=snr_db,
        silence_ratio=silence_ratio,
        silence_segments=silence_segments,
        dc_offset=round(dc_offset, 6),
    )

    checks: list[QualityCheck] = []
    issues: list[str] = []

    # Audio integrity
    if non_finite_count > 0:
        msg = f"Audio contains {non_finite_count} non-finite (NaN/Inf) samples."
        checks.append(QualityCheck("integrity", "fail", non_finite_count, 0, msg))
        issues.append(msg)
    elif header_dur_diff > 0.5:
        msg = (
            f"Decoded duration ({decoded_duration_sec:.2f}s) differs from header duration "
            f"({record.duration_sec:.2f}s) by {header_dur_diff:.2f}s."
        )
        checks.append(QualityCheck("integrity", "warn", round(header_dur_diff, 3), 0.5, msg))
        issues.append(msg)
    else:
        checks.append(QualityCheck("integrity", "pass", round(header_dur_diff, 3), 0.5, "OK"))

    # Sample rate
    if metrics.sample_rate_hz >= cfg.min_sample_rate_hz:
        checks.append(QualityCheck("sample_rate", "pass", metrics.sample_rate_hz, cfg.min_sample_rate_hz, "OK"))
    else:
        msg = f"Sample rate {metrics.sample_rate_hz} Hz is below minimum {cfg.min_sample_rate_hz} Hz."
        checks.append(QualityCheck("sample_rate", "fail", metrics.sample_rate_hz, cfg.min_sample_rate_hz, msg))
        issues.append(msg)

    # Bit depth
    is_lossy = codec in {"mp3", "aac", "opus", "vorbis"} or record.extension == ".mp3"
    if bit_depth is None:
        if is_lossy and cfg.allow_unknown_bit_depth_for_lossy:
            checks.append(
                QualityCheck("bit_depth", "pass", None, cfg.allowed_bit_depths, "Not applicable for lossy codec.")
            )
        else:
            msg = "Bit depth could not be determined."
            checks.append(QualityCheck("bit_depth", "warn", None, cfg.allowed_bit_depths, msg))
            issues.append(msg)
    elif bit_depth in cfg.allowed_bit_depths:
        checks.append(QualityCheck("bit_depth", "pass", bit_depth, cfg.allowed_bit_depths, "OK"))
    else:
        msg = f"Bit depth {bit_depth}-bit is not in allowed set {cfg.allowed_bit_depths}."
        checks.append(QualityCheck("bit_depth", "fail", bit_depth, cfg.allowed_bit_depths, msg))
        issues.append(msg)

    # Channels
    if metrics.channels in cfg.allowed_channels:
        checks.append(QualityCheck("channels", "pass", metrics.channels, cfg.allowed_channels, "OK"))
    else:
        msg = f"Channel count {metrics.channels} not in allowed set {cfg.allowed_channels}."
        checks.append(QualityCheck("channels", "fail", metrics.channels, cfg.allowed_channels, msg))
        issues.append(msg)

    # Codec
    allowed_codecs = {c.lower() for c in cfg.allowed_codecs}
    if codec is None:
        msg = "Audio codec could not be determined."
        checks.append(QualityCheck("codec", "warn", None, sorted(allowed_codecs), msg))
        issues.append(msg)
    elif codec in allowed_codecs:
        checks.append(QualityCheck("codec", "pass", codec, sorted(allowed_codecs), "OK"))
    else:
        msg = f"Codec '{codec}' is not in allowed list {sorted(allowed_codecs)}."
        checks.append(QualityCheck("codec", "fail", codec, sorted(allowed_codecs), msg))
        issues.append(msg)

    # Duration
    if duration_sec < cfg.min_duration_sec:
        msg = f"Duration {duration_sec:.2f}s is below minimum {cfg.min_duration_sec:.2f}s."
        checks.append(
            QualityCheck("duration", "fail", round(duration_sec, 3), [cfg.min_duration_sec, cfg.max_duration_sec], msg)
        )
        issues.append(msg)
    elif duration_sec > cfg.max_duration_sec:
        msg = f"Duration {duration_sec:.2f}s exceeds maximum {cfg.max_duration_sec:.2f}s."
        checks.append(
            QualityCheck("duration", "fail", round(duration_sec, 3), [cfg.min_duration_sec, cfg.max_duration_sec], msg)
        )
        issues.append(msg)
    else:
        checks.append(
            QualityCheck("duration", "pass", round(duration_sec, 3), [cfg.min_duration_sec, cfg.max_duration_sec], "OK")
        )

    # Clipping
    if clipping_ratio >= cfg.max_clipping_ratio_fail:
        msg = f"Severe clipping detected ({clipping_ratio:.4%} of samples)."
        checks.append(
            QualityCheck("clipping", "fail", metrics.clipping_ratio, cfg.max_clipping_ratio_fail, msg)
        )
        issues.append(msg)
    elif clipping_ratio >= cfg.max_clipping_ratio_warn:
        msg = f"Moderate clipping detected ({clipping_ratio:.4%} of samples)."
        checks.append(
            QualityCheck("clipping", "warn", metrics.clipping_ratio, cfg.max_clipping_ratio_warn, msg)
        )
        issues.append(msg)
    else:
        checks.append(QualityCheck("clipping", "pass", metrics.clipping_ratio, cfg.max_clipping_ratio_warn, "OK"))

    # Background noise / SNR (only meaningfully penalize if audio isn't pure silence)
    if silence_ratio < 0.999:
        if snr_db < cfg.min_snr_db_fail:
            msg = f"Very low SNR ({snr_db:.1f} dB; noise floor {noise_floor_db:.1f} dBFS)."
            checks.append(QualityCheck("snr_noise", "fail", snr_db, cfg.min_snr_db_fail, msg))
            issues.append(msg)
        elif snr_db < cfg.min_snr_db_warn:
            msg = f"Low SNR ({snr_db:.1f} dB; noise floor {noise_floor_db:.1f} dBFS)."
            checks.append(QualityCheck("snr_noise", "warn", snr_db, cfg.min_snr_db_warn, msg))
            issues.append(msg)
        else:
            checks.append(QualityCheck("snr_noise", "pass", snr_db, cfg.min_snr_db_warn, "OK"))
    else:
        checks.append(
            QualityCheck("snr_noise", "warn", snr_db, cfg.min_snr_db_warn, "Recording is effectively silent.")
        )

    # Silence
    if silence_ratio >= cfg.max_silence_ratio_fail:
        msg = f"Excessive silence ({silence_ratio:.1%})."
        checks.append(QualityCheck("silence", "fail", silence_ratio, cfg.max_silence_ratio_fail, msg))
        issues.append(msg)
    elif silence_ratio >= cfg.max_silence_ratio_warn:
        msg = f"High silence ratio ({silence_ratio:.1%})."
        checks.append(QualityCheck("silence", "warn", silence_ratio, cfg.max_silence_ratio_warn, msg))
        issues.append(msg)
    else:
        checks.append(QualityCheck("silence", "pass", silence_ratio, cfg.max_silence_ratio_warn, "OK"))

    statuses = {c.status for c in checks}
    if "fail" in statuses:
        overall = "rejected"
    elif "warn" in statuses:
        overall = "warning"
    else:
        overall = "accepted"

    return QualityResult(
        file_id=record.file_id,
        status=overall,
        metrics=metrics,
        checks=checks,
        issues=issues,
    )
