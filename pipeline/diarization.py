"""Module 5: Local speaker diarization with speaker IDs, transitions, and overlap detection.

Uses pyannote.audio locally. Never fabricates speaker labels when pyannote.audio or
required Hugging Face authorization is unavailable.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from .config import DiarizationConfig
from .models import (
    DiarizationResult,
    OverlapSegment,
    SpeakerSegment,
    SpeakerTransition,
    to_plain_dict,
)


def _safe_stem(file_id: str) -> str:
    return Path(file_id).stem.replace(" ", "_")


def detect_speaker_transitions(segments: list[SpeakerSegment]) -> list[SpeakerTransition]:
    """Identify chronological speaker-change transitions and inter-turn gaps/overlaps."""
    ordered = sorted(segments, key=lambda s: (s.start_sec, s.end_sec, s.speaker_id))
    transitions: list[SpeakerTransition] = []
    for prev, curr in zip(ordered, ordered[1:]):
        if curr.speaker_id != prev.speaker_id:
            gap = round(curr.start_sec - prev.end_sec, 4)
            transitions.append(
                SpeakerTransition(
                    from_speaker=prev.speaker_id,
                    to_speaker=curr.speaker_id,
                    time_sec=round(curr.start_sec, 4),
                    gap_sec=gap,
                )
            )
    return transitions


def detect_overlapping_speech(
    segments: list[SpeakerSegment],
    min_duration_sec: float = 0.05,
) -> list[OverlapSegment]:
    """Detect intervals where two or more distinct speakers overlap simultaneously."""
    if len(segments) < 2:
        return []

    events: list[tuple[float, int, str]] = []
    for seg in segments:
        if seg.end_sec > seg.start_sec:
            events.append((seg.start_sec, 1, seg.speaker_id))
            events.append((seg.end_sec, -1, seg.speaker_id))
    events.sort(key=lambda e: (e[0], e[1]))

    active_counts: dict[str, int] = {}
    overlaps: list[OverlapSegment] = []
    prev_time: float | None = None

    for time_pt, delta, spk in events:
        if prev_time is not None and time_pt > prev_time:
            active_speakers = sorted(s for s, c in active_counts.items() if c > 0)
            if len(active_speakers) >= 2:
                dur = time_pt - prev_time
                if overlaps and overlaps[-1].speakers == active_speakers and abs(overlaps[-1].end_sec - prev_time) < 1e-6:
                    overlaps[-1].end_sec = round(time_pt, 4)
                    overlaps[-1].duration_sec = round(overlaps[-1].end_sec - overlaps[-1].start_sec, 4)
                elif dur >= min_duration_sec:
                    overlaps.append(
                        OverlapSegment(
                            start_sec=round(prev_time, 4),
                            end_sec=round(time_pt, 4),
                            duration_sec=round(dur, 4),
                            speakers=active_speakers,
                        )
                    )
        active_counts[spk] = active_counts.get(spk, 0) + delta
        if active_counts[spk] <= 0:
            active_counts.pop(spk, None)
        prev_time = time_pt

    return [o for o in overlaps if o.duration_sec >= min_duration_sec]


def write_rttm(file_id: str, segments: list[SpeakerSegment], output_path: Path) -> None:
    """Export diarization segments in standard NIST RTTM format."""
    uri = _safe_stem(file_id)
    lines = [
        f"SPEAKER {uri} 1 {s.start_sec:.3f} {s.duration_sec:.3f} <NA> <NA> {s.speaker_id} <NA> <NA>"
        for s in sorted(segments, key=lambda x: (x.start_sec, x.end_sec))
    ]
    output_path.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")


def _load_pyannote_pipeline(cfg: DiarizationConfig) -> tuple[Any | None, str | None, str | None]:
    """Load pyannote.audio Pipeline. Returns (pipeline, error_status, error_message)."""
    try:
        from pyannote.audio import Pipeline  # type: ignore
    except ImportError:
        return (
            None,
            "missing_dependency",
            (
                "pyannote.audio is not installed. Install optional ML dependencies "
                "(`pip install -r requirements-ml.txt`) to run local diarization. "
                "No speaker labels fabricated."
            ),
        )

    if cfg.local_model_path:
        local_path = Path(cfg.local_model_path)
        if not local_path.exists():
            return None, "error", f"Local diarization model path not found: {local_path}"
        source: str = str(local_path)
        token: str | None = None
    else:
        token = os.environ.get(cfg.hf_token_env)
        if not token:
            return (
                None,
                "auth_required",
                (
                    f"Environment variable '{cfg.hf_token_env}' is not set. "
                    f"pyannote model '{cfg.model_name}' requires Hugging Face authentication "
                    "or a configured `local_model_path`. No speaker labels fabricated."
                ),
            )
        source = cfg.model_name

    try:
        try:
            pipe = Pipeline.from_pretrained(source, token=token) if token else Pipeline.from_pretrained(source)
        except TypeError:
            # Compatibility with pyannote.audio 3.x which uses use_auth_token
            pipe = Pipeline.from_pretrained(source, use_auth_token=token) if token else Pipeline.from_pretrained(source)

        device_choice = cfg.device
        if device_choice == "auto":
            try:
                import torch  # type: ignore

                device_choice = "cuda" if torch.cuda.is_available() else "cpu"
            except Exception:
                device_choice = "cpu"
        if device_choice == "cuda":
            import torch  # type: ignore

            pipe.to(torch.device("cuda"))
        return pipe, None, None
    except Exception as exc:
        return None, "error", f"Failed to initialize pyannote.audio pipeline: {exc}"


def _extract_segments_from_annotation(annotation: Any) -> list[SpeakerSegment]:
    segments: list[SpeakerSegment] = []
    if hasattr(annotation, "speaker_diarization"):
        # pyannote.audio 4.x DiarizeOutput compatibility
        annotation = annotation.speaker_diarization
    for turn, _, speaker in annotation.itertracks(yield_label=True):
        start = round(float(turn.start), 4)
        end = round(float(turn.end), 4)
        if end > start:
            segments.append(
                SpeakerSegment(
                    speaker_id=str(speaker),
                    start_sec=start,
                    end_sec=end,
                    duration_sec=round(end - start, 4),
                )
            )
    segments.sort(key=lambda s: (s.start_sec, s.end_sec, s.speaker_id))
    return segments


def diarize_audio(
    file_id: str,
    audio_path: str | Path,
    output_dir: str | Path,
    cfg: DiarizationConfig,
    pipeline_obj: Any | None = None,
) -> DiarizationResult:
    """Run local speaker diarization and export speaker segments, transitions, and overlaps."""
    audio_str = str(Path(audio_path).resolve())
    if not cfg.enabled:
        return DiarizationResult(
            file_id=file_id,
            status="skipped_disabled",
            audio_path=audio_str,
            backend=cfg.backend,
            model_name=cfg.model_name,
            message="Speaker diarization disabled in configuration.",
        )

    if not Path(audio_str).exists():
        return DiarizationResult(
            file_id=file_id,
            status="error",
            audio_path=audio_str,
            backend=cfg.backend,
            model_name=cfg.model_name,
            message=f"Audio file not found: {audio_str}",
        )

    if pipeline_obj is None:
        pipeline_obj, err_status, err_msg = _load_pyannote_pipeline(cfg)
        if pipeline_obj is None:
            return DiarizationResult(
                file_id=file_id,
                status=err_status or "error",
                audio_path=audio_str,
                backend=cfg.backend,
                model_name=cfg.model_name,
                message=err_msg,
            )

    kwargs: dict[str, Any] = {}
    if cfg.min_speakers is not None:
        kwargs["min_speakers"] = cfg.min_speakers
    if cfg.max_speakers is not None:
        kwargs["max_speakers"] = cfg.max_speakers

    try:
        annotation = pipeline_obj(audio_str, **kwargs)
        segments = _extract_segments_from_annotation(annotation)
    except Exception as exc:
        return DiarizationResult(
            file_id=file_id,
            status="error",
            audio_path=audio_str,
            backend=cfg.backend,
            model_name=cfg.model_name,
            message=f"Speaker diarization failed: {exc}",
        )

    speaker_ids = sorted({s.speaker_id for s in segments})
    transitions = detect_speaker_transitions(segments)
    overlaps = detect_overlapping_speech(segments, min_duration_sec=cfg.overlap_min_duration_sec)
    overlap_total = round(sum(o.duration_sec for o in overlaps), 4)

    out_dir = Path(output_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = _safe_stem(file_id)
    json_path = out_dir / f"{stem}.json"
    rttm_path = out_dir / f"{stem}.rttm" if cfg.export_rttm else None

    result = DiarizationResult(
        file_id=file_id,
        status="completed",
        audio_path=audio_str,
        backend=cfg.backend,
        model_name=cfg.model_name,
        num_speakers=len(speaker_ids),
        speaker_ids=speaker_ids,
        segments=segments,
        transitions=transitions,
        overlaps=overlaps,
        overlap_duration_sec=overlap_total,
        output_json=str(json_path),
        output_rttm=str(rttm_path) if rttm_path else None,
        message="Diarization completed locally.",
    )

    with json_path.open("w", encoding="utf-8") as f:
        json.dump(to_plain_dict(result), f, indent=2, ensure_ascii=False)
    if rttm_path is not None:
        write_rttm(file_id, segments, rttm_path)

    return result
