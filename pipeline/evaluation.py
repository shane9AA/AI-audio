"""Module 6: Transcript evaluation (WER/CER, speaker attribution, and timestamp accuracy).

Reports missing reference annotations explicitly and never fabricates ground truth.
"""

from __future__ import annotations

import json
import math
import re
import unicodedata
from collections import defaultdict
from pathlib import Path
from typing import Any

from .config import EvaluationConfig
from .models import ASRResult, DiarizationResult, EvaluationResult, SpeakerSegment, TranscriptSegment

try:
    import jiwer  # type: ignore
except ImportError:  # pragma: no cover
    jiwer = None


_SPACE_RE = re.compile(r"\s+")


def normalize_text(text: str, cfg: EvaluationConfig) -> str:
    """Normalize text consistently before WER/CER calculation.

    Uses Unicode general categories to strip punctuation (P*) and symbols (S*)
    while preserving combining marks/matras (M*) required for Indic scripts
    such as Devanagari (Hindi).
    """
    out = unicodedata.normalize("NFC", text or "")
    if cfg.lowercase:
        out = out.lower()
    if cfg.strip_punctuation:
        out = "".join(" " if unicodedata.category(ch)[0] in ("P", "S") else ch for ch in out)
    if cfg.collapse_whitespace:
        out = _SPACE_RE.sub(" ", out).strip()
    return out


def _levenshtein_counts(ref: list[str], hyp: list[str]) -> tuple[int, int, int]:
    """Compute (substitutions, deletions, insertions) via dynamic programming."""
    n, m = len(ref), len(hyp)
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    bt = [[0] * (m + 1) for _ in range(n + 1)]  # 0=match/sub, 1=del, 2=ins
    for i in range(1, n + 1):
        dp[i][0] = i
        bt[i][0] = 1
    for j in range(1, m + 1):
        dp[0][j] = j
        bt[0][j] = 2

    for i in range(1, n + 1):
        for j in range(1, m + 1):
            cost = 0 if ref[i - 1] == hyp[j - 1] else 1
            sub = dp[i - 1][j - 1] + cost
            dele = dp[i - 1][j] + 1
            ins = dp[i][j - 1] + 1
            best = min(sub, dele, ins)
            dp[i][j] = best
            if best == sub:
                bt[i][j] = 0
            elif best == dele:
                bt[i][j] = 1
            else:
                bt[i][j] = 2

    i, j = n, m
    subs = dels = ins_c = 0
    while i > 0 or j > 0:
        move = bt[i][j]
        if i > 0 and j > 0 and move == 0:
            if ref[i - 1] != hyp[j - 1]:
                subs += 1
            i -= 1
            j -= 1
        elif i > 0 and move == 1:
            dels += 1
            i -= 1
        else:
            ins_c += 1
            j -= 1
    return subs, dels, ins_c


def compute_wer_and_cer(
    reference_text: str,
    hypothesis_text: str,
    cfg: EvaluationConfig,
) -> dict[str, Any]:
    """Calculate WER, CER, and edit-distance breakdown."""
    ref_norm = normalize_text(reference_text, cfg)
    hyp_norm = normalize_text(hypothesis_text, cfg)
    ref_words = ref_norm.split() if ref_norm else []
    hyp_words = hyp_norm.split() if hyp_norm else []

    if not ref_words:
        return {
            "wer": None,
            "cer": None,
            "substitutions": None,
            "deletions": None,
            "insertions": None,
            "reference_word_count": 0,
        }

    if jiwer is not None:
        out = jiwer.process_words(ref_norm, hyp_norm)
        cer_val = float(jiwer.cer(ref_norm, hyp_norm))
        return {
            "wer": round(float(out.wer), 4),
            "cer": round(cer_val, 4),
            "substitutions": int(out.substitutions),
            "deletions": int(out.deletions),
            "insertions": int(out.insertions),
            "reference_word_count": len(ref_words),
        }

    subs, dels, ins_c = _levenshtein_counts(ref_words, hyp_words)
    wer_val = (subs + dels + ins_c) / len(ref_words)
    ref_chars = list(ref_norm.replace(" ", ""))
    hyp_chars = list(hyp_norm.replace(" ", ""))
    if ref_chars:
        c_sub, c_del, c_ins = _levenshtein_counts(ref_chars, hyp_chars)
        cer_val = (c_sub + c_del + c_ins) / len(ref_chars)
    else:
        cer_val = 0.0
    return {
        "wer": round(float(wer_val), 4),
        "cer": round(float(cer_val), 4),
        "substitutions": subs,
        "deletions": dels,
        "insertions": ins_c,
        "reference_word_count": len(ref_words),
    }


def evaluate_speaker_attribution(
    ref_segments: list[SpeakerSegment],
    hyp_segments: list[SpeakerSegment],
    frame_ms: float = 100.0,
) -> dict[str, Any]:
    """Evaluate speaker attribution on a discrete frame grid using optimal greedy/Hungarian mapping.

    Returns speaker_attribution_accuracy, diarization_error_rate_proxy,
    missed_speech_ratio, false_alarm_ratio, speaker_confusion_ratio, and speaker_mapping.
    """
    if not ref_segments:
        return {}

    step = max(0.01, frame_ms / 1000.0)
    max_end = max(
        [s.end_sec for s in ref_segments] + [s.end_sec for s in hyp_segments],
        default=0.0,
    )
    if max_end <= 0:
        return {}

    n_frames = int(math.ceil(max_end / step))
    ref_grid: list[set[str]] = [set() for _ in range(n_frames)]
    hyp_grid: list[set[str]] = [set() for _ in range(n_frames)]

    for seg in ref_segments:
        for idx in range(max(0, int(seg.start_sec / step)), min(n_frames, int(math.ceil(seg.end_sec / step)))):
            ref_grid[idx].add(seg.speaker_id)
    for seg in hyp_segments:
        for idx in range(max(0, int(seg.start_sec / step)), min(n_frames, int(math.ceil(seg.end_sec / step)))):
            hyp_grid[idx].add(seg.speaker_id)

    # Co-occurrence matrix for speaker ID alignment (permutation-invariant)
    cooc: dict[tuple[str, str], int] = defaultdict(int)
    for r_set, h_set in zip(ref_grid, hyp_grid):
        for r_spk in r_set:
            for h_spk in h_set:
                cooc[(h_spk, r_spk)] += 1

    # Greedy maximum-weight bipartite matching (exact for small speaker counts via scipy if available)
    hyp_speakers = sorted({s.speaker_id for s in hyp_segments})
    ref_speakers = sorted({s.speaker_id for s in ref_segments})
    mapping: dict[str, str] = {}

    if hyp_speakers and ref_speakers:
        try:
            import numpy as np
            from scipy.optimize import linear_sum_assignment

            matrix = np.zeros((len(hyp_speakers), len(ref_speakers)), dtype=np.float64)
            for i, h_spk in enumerate(hyp_speakers):
                for j, r_spk in enumerate(ref_speakers):
                    matrix[i, j] = -float(cooc.get((h_spk, r_spk), 0))
            row_ind, col_ind = linear_sum_assignment(matrix)
            for i, j in zip(row_ind, col_ind):
                if cooc.get((hyp_speakers[i], ref_speakers[j]), 0) > 0:
                    mapping[hyp_speakers[i]] = ref_speakers[j]
        except Exception:
            used_ref: set[str] = set()
            for (h_spk, r_spk), _count in sorted(cooc.items(), key=lambda kv: kv[1], reverse=True):
                if h_spk not in mapping and r_spk not in used_ref:
                    mapping[h_spk] = r_spk
                    used_ref.add(r_spk)

    total_ref_speaker_frames = 0
    missed = 0
    false_alarm = 0
    confusion = 0
    correct = 0

    for r_set, h_set in zip(ref_grid, hyp_grid):
        mapped_h = {mapping.get(h, h) for h in h_set}
        r_len = len(r_set)
        h_len = len(mapped_h)
        total_ref_speaker_frames += r_len
        if r_len == 0 and h_len == 0:
            continue
        inter = len(r_set & mapped_h)
        correct += inter
        if h_len < r_len:
            missed += r_len - h_len
            confusion += min(r_len, h_len) - inter
        elif h_len > r_len:
            false_alarm += h_len - r_len
            confusion += min(r_len, h_len) - inter
        else:
            confusion += r_len - inter

    if total_ref_speaker_frames == 0:
        return {}

    miss_ratio = missed / total_ref_speaker_frames
    fa_ratio = false_alarm / total_ref_speaker_frames
    conf_ratio = confusion / total_ref_speaker_frames
    der_proxy = miss_ratio + fa_ratio + conf_ratio
    acc = correct / total_ref_speaker_frames

    return {
        "speaker_attribution_accuracy": round(acc, 4),
        "diarization_error_rate_proxy": round(der_proxy, 4),
        "missed_speech_ratio": round(miss_ratio, 4),
        "false_alarm_ratio": round(fa_ratio, 4),
        "speaker_confusion_ratio": round(conf_ratio, 4),
        "speaker_mapping": mapping,
    }


def evaluate_timestamps(
    ref_segments: list[TranscriptSegment],
    hyp_segments: list[TranscriptSegment],
) -> dict[str, Any]:
    """Evaluate start/end timestamp boundary accuracy by nearest-overlap segment pairing."""
    if not ref_segments or not hyp_segments:
        return {}

    errors: list[float] = []
    compared = 0
    for r_seg in ref_segments:
        best_hyp = max(
            hyp_segments,
            key=lambda h: max(0.0, min(r_seg.end_sec, h.end_sec) - max(r_seg.start_sec, h.start_sec)),
        )
        overlap = max(0.0, min(r_seg.end_sec, best_hyp.end_sec) - max(r_seg.start_sec, best_hyp.start_sec))
        if overlap > 0:
            errors.append(abs(best_hyp.start_sec - r_seg.start_sec))
            errors.append(abs(best_hyp.end_sec - r_seg.end_sec))
            compared += 1

    if not errors:
        return {"compared_segments": 0}

    mae = sum(errors) / len(errors)
    rmse = math.sqrt(sum(e * e for e in errors) / len(errors))
    max_err = max(errors)
    return {
        "timestamp_mae_sec": round(mae, 4),
        "timestamp_rmse_sec": round(rmse, 4),
        "timestamp_max_error_sec": round(max_err, 4),
        "compared_segments": compared,
    }


def find_reference_file(file_id: str, reference_dir: str | Path) -> Path | None:
    """Locate a matching reference annotation (.json or .txt) for `file_id`."""
    ref_dir = Path(reference_dir)
    if not ref_dir.exists():
        return None
    stem = Path(file_id).stem
    for candidate in (
        ref_dir / f"{stem}.json",
        ref_dir / f"{stem}.ref.json",
        ref_dir / f"{stem}.txt",
        ref_dir / f"{stem}.ref.txt",
    ):
        if candidate.exists():
            return candidate
    return None


def _load_reference(ref_path: Path) -> tuple[str | None, list[TranscriptSegment], list[SpeakerSegment]]:
    """Parse reference transcript/speaker annotation from JSON or plain TXT."""
    if ref_path.suffix.lower() == ".txt":
        text = ref_path.read_text(encoding="utf-8").strip()
        return (text or None), [], []

    with ref_path.open("r", encoding="utf-8") as f:
        data = json.load(f)

    ref_text: str | None = data.get("full_text") or data.get("text")
    t_segs: list[TranscriptSegment] = []
    s_segs: list[SpeakerSegment] = []

    for idx, seg in enumerate(data.get("segments") or []):
        start = float(seg.get("start_sec", seg.get("start", 0.0)))
        end = float(seg.get("end_sec", seg.get("end", start)))
        text = str(seg.get("text", "")).strip()
        if text:
            t_segs.append(TranscriptSegment(id=idx, start_sec=start, end_sec=end, text=text))
        speaker = seg.get("speaker_id") or seg.get("speaker")
        if speaker and end > start:
            s_segs.append(SpeakerSegment(speaker_id=str(speaker), start_sec=start, end_sec=end, duration_sec=end - start))

    for spk_seg in data.get("speaker_segments") or []:
        start = float(spk_seg.get("start_sec", spk_seg.get("start", 0.0)))
        end = float(spk_seg.get("end_sec", spk_seg.get("end", start)))
        speaker = spk_seg.get("speaker_id") or spk_seg.get("speaker")
        if speaker and end > start:
            s_segs.append(SpeakerSegment(speaker_id=str(speaker), start_sec=start, end_sec=end, duration_sec=end - start))

    if ref_text is None and t_segs:
        ref_text = " ".join(s.text for s in t_segs).strip()
    return ref_text, t_segs, s_segs


def evaluate_recording(
    file_id: str,
    reference_dir: str | Path,
    asr_result: ASRResult | None,
    diarization_result: DiarizationResult | None,
    cfg: EvaluationConfig,
) -> EvaluationResult:
    """Compare generated ASR & diarization outputs with reference annotations."""
    if not cfg.enabled:
        return EvaluationResult(
            file_id=file_id,
            status="skipped_disabled",
            message="Evaluation disabled in configuration.",
        )

    missing: list[str] = []
    ref_path = find_reference_file(file_id, reference_dir)
    if ref_path is None:
        missing.append("reference_transcript")
        return EvaluationResult(
            file_id=file_id,
            status="missing_reference",
            missing_annotations=missing,
            message="No reference transcript found; evaluation skipped without fabricating ground truth.",
        )

    try:
        ref_text, ref_t_segs, ref_s_segs = _load_reference(ref_path)
    except Exception as exc:
        return EvaluationResult(
            file_id=file_id,
            status="error",
            reference_path=str(ref_path),
            message=f"Failed to parse reference annotation: {exc}",
        )

    result = EvaluationResult(
        file_id=file_id,
        status="completed",
        reference_path=str(ref_path),
    )

    # WER / CER
    if ref_text is None:
        missing.append("reference_text")
    elif asr_result is None or asr_result.status != "completed" or asr_result.full_text is None:
        missing.append("generated_transcript")
    else:
        wer_metrics = compute_wer_and_cer(ref_text, asr_result.full_text, cfg)
        for k, v in wer_metrics.items():
            setattr(result, k, v)

    # Timestamp accuracy
    if not ref_t_segs:
        missing.append("reference_timestamps")
    elif asr_result is None or asr_result.status != "completed" or not asr_result.segments:
        missing.append("generated_timestamps")
    else:
        ts_metrics = evaluate_timestamps(ref_t_segs, asr_result.segments)
        for k, v in ts_metrics.items():
            setattr(result, k, v)

    # Speaker attribution
    if not ref_s_segs:
        missing.append("reference_speaker_labels")
    elif diarization_result is None or diarization_result.status != "completed" or not diarization_result.segments:
        missing.append("generated_speaker_labels")
    else:
        spk_metrics = evaluate_speaker_attribution(ref_s_segs, diarization_result.segments, frame_ms=cfg.timestamp_frame_ms)
        for k, v in spk_metrics.items():
            setattr(result, k, v)

    result.missing_annotations = missing
    if result.wer is None and result.speaker_attribution_accuracy is None and result.timestamp_mae_sec is None:
        result.status = "missing_prediction"
        result.message = "Reference exists, but matching generated outputs are missing."
    elif missing:
        result.status = "partial"
        result.message = f"Partial evaluation completed. Missing: {', '.join(missing)}."
    else:
        result.status = "completed"
        result.message = "Full transcript, speaker, and timestamp evaluation completed."
    return result
