"""Module 4: Local multilingual speech recognition using faster-whisper.

Never uploads audio to third-party APIs and never fabricates transcripts when the
ASR backend or model is unavailable.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .config import ASRConfig
from .models import ASRResult, TranscriptSegment, WordTimestamp, to_plain_dict


def _safe_stem(file_id: str) -> str:
    return Path(file_id).stem.replace(" ", "_")


def _format_srt_timestamp(seconds: float) -> str:
    ms_total = max(0, int(round(seconds * 1000.0)))
    hours, rem = divmod(ms_total, 3600_000)
    minutes, rem = divmod(rem, 60_000)
    secs, ms = divmod(rem, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{ms:03d}"


def write_srt(segments: list[TranscriptSegment], output_path: Path) -> None:
    lines: list[str] = []
    for idx, seg in enumerate(segments, start=1):
        lines.append(str(idx))
        lines.append(f"{_format_srt_timestamp(seg.start_sec)} --> {_format_srt_timestamp(seg.end_sec)}")
        lines.append(seg.text.strip())
        lines.append("")
    output_path.write_text("\n".join(lines), encoding="utf-8")


def _resolve_device(requested: str) -> str:
    if requested != "auto":
        return requested
    try:
        import ctranslate2  # type: ignore

        if ctranslate2.get_cuda_device_count() > 0:
            return "cuda"
    except Exception:
        pass
    return "cpu"


def _load_whisper_model(cfg: ASRConfig) -> Any:
    from faster_whisper import WhisperModel  # type: ignore

    device = _resolve_device(cfg.device)
    compute_type = cfg.compute_type
    if device == "cpu" and compute_type == "float16":
        compute_type = "int8"
    return WhisperModel(
        cfg.model_size,
        device=device,
        compute_type=compute_type,
        local_files_only=cfg.local_files_only,
    )


def transcribe_audio(
    file_id: str,
    audio_path: str | Path,
    output_dir: str | Path,
    cfg: ASRConfig,
    model: Any | None = None,
) -> ASRResult:
    """Transcribe a single local audio file with faster-whisper, preserving timestamps."""
    audio_str = str(Path(audio_path).resolve())
    if not cfg.enabled:
        return ASRResult(
            file_id=file_id,
            status="skipped_disabled",
            audio_path=audio_str,
            backend=cfg.backend,
            model_size=cfg.model_size,
            message="ASR disabled in configuration.",
        )

    if not Path(audio_str).exists():
        return ASRResult(
            file_id=file_id,
            status="error",
            audio_path=audio_str,
            backend=cfg.backend,
            model_size=cfg.model_size,
            message=f"Audio file not found: {audio_str}",
        )

    if model is None:
        try:
            model = _load_whisper_model(cfg)
        except ImportError:
            return ASRResult(
                file_id=file_id,
                status="missing_dependency",
                audio_path=audio_str,
                backend=cfg.backend,
                model_size=cfg.model_size,
                message=(
                    "faster-whisper is not installed. Install optional ML dependencies "
                    "(`pip install -r requirements-ml.txt`) to run local ASR. No transcript fabricated."
                ),
            )
        except Exception as exc:
            return ASRResult(
                file_id=file_id,
                status="error",
                audio_path=audio_str,
                backend=cfg.backend,
                model_size=cfg.model_size,
                message=f"Failed to load faster-whisper model '{cfg.model_size}': {exc}",
            )

    try:
        # Load locally to 16 kHz mono float32 so faster-whisper bypasses PyAV version quirks
        # (e.g. av>=19 removing `metadata_errors` from av.open).
        import librosa
        import numpy as np

        audio_input: Any = audio_str
        if hasattr(model, "transcribe") and type(model).__module__.startswith("faster_whisper"):
            wav_16k, _ = librosa.load(audio_str, sr=16000, mono=True)
            audio_input = np.asarray(wav_16k, dtype=np.float32)

        raw_segments, info = model.transcribe(
            audio_input,
            language=cfg.language,
            beam_size=cfg.beam_size,
            vad_filter=cfg.vad_filter,
            word_timestamps=cfg.word_timestamps,
            no_speech_threshold=cfg.no_speech_threshold,
            log_prob_threshold=cfg.log_prob_threshold,
            condition_on_previous_text=cfg.condition_on_previous_text,
        )
        segments: list[TranscriptSegment] = []
        detected_lang = getattr(info, "language", None)
        lang_prob = getattr(info, "language_probability", None)
        for idx, seg in enumerate(raw_segments):
            words: list[WordTimestamp] = []
            for w in (getattr(seg, "words", None) or []):
                words.append(
                    WordTimestamp(
                        word=str(getattr(w, "word", "")).strip(),
                        start_sec=round(float(getattr(w, "start", 0.0)), 3),
                        end_sec=round(float(getattr(w, "end", 0.0)), 3),
                        probability=(
                            round(float(w.probability), 4) if getattr(w, "probability", None) is not None else None
                        ),
                    )
                )
            segments.append(
                TranscriptSegment(
                    id=idx,
                    start_sec=round(float(getattr(seg, "start", 0.0)), 3),
                    end_sec=round(float(getattr(seg, "end", 0.0)), 3),
                    text=str(getattr(seg, "text", "")).strip(),
                    language=detected_lang,
                    avg_logprob=(
                        round(float(seg.avg_logprob), 4) if getattr(seg, "avg_logprob", None) is not None else None
                    ),
                    no_speech_prob=(
                        round(float(seg.no_speech_prob), 4)
                        if getattr(seg, "no_speech_prob", None) is not None
                        else None
                    ),
                    words=words,
                )
            )
    except Exception as exc:
        return ASRResult(
            file_id=file_id,
            status="error",
            audio_path=audio_str,
            backend=cfg.backend,
            model_size=cfg.model_size,
            message=f"ASR transcription failed: {exc}",
        )

    out_dir = Path(output_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = _safe_stem(file_id)
    full_text = " ".join(s.text for s in segments if s.text).strip()

    json_path = out_dir / f"{stem}.json"
    txt_path = out_dir / f"{stem}.txt" if cfg.export_txt else None
    srt_path = out_dir / f"{stem}.srt" if cfg.export_srt else None

    result = ASRResult(
        file_id=file_id,
        status="completed",
        audio_path=audio_str,
        backend=cfg.backend,
        model_size=cfg.model_size,
        detected_language=detected_lang,
        language_probability=round(float(lang_prob), 4) if lang_prob is not None else None,
        full_text=full_text,
        segments=segments,
        output_json=str(json_path),
        output_srt=str(srt_path) if srt_path else None,
        output_txt=str(txt_path) if txt_path else None,
        message="Transcription completed locally.",
    )

    with json_path.open("w", encoding="utf-8") as f:
        json.dump(to_plain_dict(result), f, indent=2, ensure_ascii=False)
    if txt_path is not None:
        txt_path.write_text(full_text + ("\n" if full_text else ""), encoding="utf-8")
    if srt_path is not None:
        write_srt(segments, srt_path)

    return result
