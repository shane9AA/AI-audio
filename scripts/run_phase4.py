"""Phase 4 ASR & diarization benchmark runner.

Preserves all Phase 3 reports, original audio, and ground-truth references.
Saves all outputs strictly under reports/phase4/.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import time
from pathlib import Path
from typing import Any

# Ensure repo root is importable when invoked as `python scripts/run_phase4.py`
REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


def _register_nvidia_dlls() -> list[str]:
    """Add pip-installed nvidia/*/bin directories to Windows DLL search path."""
    added: list[str] = []
    if sys.platform != "win32":
        return added
    venv_sp = Path(sys.executable).resolve().parent.parent / "Lib" / "site-packages" / "nvidia"
    if venv_sp.exists():
        for bin_dir in venv_sp.glob("*/bin"):
            if bin_dir.is_dir():
                try:
                    os.add_dll_directory(str(bin_dir))
                except OSError:
                    pass
                os.environ["PATH"] = str(bin_dir) + os.pathsep + os.environ.get("PATH", "")
                added.append(str(bin_dir))
    return added


_register_nvidia_dlls()

import librosa  # noqa: E402
import numpy as np  # noqa: E402
from faster_whisper import WhisperModel  # noqa: E402

from pipeline.config import EvaluationConfig  # noqa: E402
from pipeline.evaluation import compute_wer_and_cer, evaluate_timestamps, normalize_text  # noqa: E402
from pipeline.models import TranscriptSegment  # noqa: E402


def _union_len(intervals: list[tuple[float, float]]) -> float:
    if not intervals:
        return 0.0
    iv = sorted(intervals)
    cur_s, cur_e = iv[0]
    total = 0.0
    for s, e in iv[1:]:
        if s <= cur_e:
            cur_e = max(cur_e, e)
        else:
            total += cur_e - cur_s
            cur_s, cur_e = s, e
    return total + (cur_e - cur_s)


def _coverage_metrics(
    duration_sec: float,
    ref_segs: list[dict[str, Any]],
    gen_segs: list[dict[str, Any]],
    step: float = 0.1,
) -> dict[str, float]:
    n = max(1, int(duration_sec / step) + 1)
    ref_cnt = np.zeros(n, dtype=np.int32)
    gen_cov = np.zeros(n, dtype=bool)
    for s in ref_segs:
        ref_cnt[int(float(s["start_sec"]) / step) : min(n, int(float(s["end_sec"]) / step) + 1)] += 1
    for s in gen_segs:
        gen_cov[int(float(s["start_sec"]) / step) : min(n, int(float(s["end_sec"]) / step) + 1)] = True
    single_mask = ref_cnt == 1
    ovlp_mask = ref_cnt >= 2
    ref_union = _union_len([(float(s["start_sec"]), float(s["end_sec"])) for s in ref_segs])
    gen_union = _union_len([(float(s["start_sec"]), float(s["end_sec"])) for s in gen_segs])
    return {
        "speech_coverage_pct": round((gen_union / ref_union * 100.0) if ref_union > 0 else 0.0, 2),
        "single_speaker_coverage_pct": round(
            float((gen_cov & single_mask).sum() / single_mask.sum() * 100.0) if single_mask.sum() > 0 else 0.0, 2
        ),
        "overlap_coverage_pct": round(
            float((gen_cov & ovlp_mask).sum() / ovlp_mask.sum() * 100.0) if ovlp_mask.sum() > 0 else 0.0, 2
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--name", required=True, help="Experiment config name (e.g. small_vad_off).")
    parser.add_argument("--model", required=True, help="faster-whisper model name or HF CT2 repo ID.")
    parser.add_argument("--device", default="cuda", choices=["cuda", "cpu"])
    parser.add_argument("--compute-type", default="int8_float16")
    parser.add_argument("--language", default="hi")
    parser.add_argument("--vad-filter", action="store_true", default=False)
    parser.add_argument("--no-speech-threshold", type=str, default="0.6")
    parser.add_argument("--log-prob-threshold", type=str, default="-1.0")
    parser.add_argument("--no-condition-prev", action="store_true", default=False)
    parser.add_argument("--beam-size", type=int, default=5)
    parser.add_argument("--files", nargs="*", default=None, help="Optional subset of Hindi stems.")
    args = parser.parse_args()

    no_speech_thr = None if args.no_speech_threshold.lower() == "none" else float(args.no_speech_threshold)
    log_prob_thr = None if args.log_prob_threshold.lower() == "none" else float(args.log_prob_threshold)
    cond_prev = not args.no_condition_prev

    audio_dir = REPO_ROOT / "audio" / "raw" / "indic-diarbench-hindi"
    ref_dir = REPO_ROOT / "transcripts" / "reference"
    out_dir = REPO_ROOT / "reports" / "phase4"
    tx_dir = out_dir / "transcripts" / args.name
    tx_dir.mkdir(parents=True, exist_ok=True)

    wavs = sorted(audio_dir.glob("*.wav"))
    if args.files:
        wanted = set(args.files)
        wavs = [w for w in wavs if w.stem in wanted]
    if not wavs:
        print("No matching WAV files found.", file=sys.stderr)
        return 1

    print(
        f"[Phase4] Loading model={args.model} device={args.device} compute={args.compute_type} "
        f"vad={args.vad_filter} no_speech_thr={no_speech_thr} log_prob_thr={log_prob_thr} cond_prev={cond_prev}",
        flush=True,
    )
    t_load = time.perf_counter()
    model = WhisperModel(args.model, device=args.device, compute_type=args.compute_type)
    print(f"[Phase4] Model loaded in {time.perf_counter() - t_load:.1f}s", flush=True)

    eval_cfg = EvaluationConfig()
    rows: list[dict[str, Any]] = []

    for wav_path in wavs:
        stem = wav_path.stem
        ref_path = ref_dir / f"{stem}.json"
        ref = json.loads(ref_path.read_text(encoding="utf-8"))
        wav, _ = librosa.load(str(wav_path), sr=16000, mono=True)
        wav = np.asarray(wav, dtype=np.float32)
        dur = len(wav) / 16000.0

        t0 = time.perf_counter()
        raw_segs, info = model.transcribe(
            wav,
            language=args.language,
            beam_size=args.beam_size,
            vad_filter=args.vad_filter,
            word_timestamps=True,
            no_speech_threshold=no_speech_thr,
            log_prob_threshold=log_prob_thr,
            condition_on_previous_text=cond_prev,
        )
        segs_out: list[dict[str, Any]] = []
        for idx, seg in enumerate(raw_segs):
            words = [
                {
                    "word": str(w.word).strip(),
                    "start_sec": round(float(w.start), 3),
                    "end_sec": round(float(w.end), 3),
                    "probability": round(float(w.probability), 4) if w.probability is not None else None,
                }
                for w in (seg.words or [])
            ]
            segs_out.append(
                {
                    "id": idx,
                    "start_sec": round(float(seg.start), 3),
                    "end_sec": round(float(seg.end), 3),
                    "text": str(seg.text).strip(),
                    "avg_logprob": round(float(seg.avg_logprob), 4) if seg.avg_logprob is not None else None,
                    "no_speech_prob": round(float(seg.no_speech_prob), 4) if seg.no_speech_prob is not None else None,
                    "words": words,
                }
            )
        elapsed = time.perf_counter() - t0
        full_text = " ".join(s["text"] for s in segs_out if s["text"]).strip()

        (tx_dir / f"{stem}.json").write_text(
            json.dumps(
                {
                    "config_name": args.name,
                    "model": args.model,
                    "device": args.device,
                    "compute_type": args.compute_type,
                    "vad_filter": args.vad_filter,
                    "no_speech_threshold": no_speech_thr,
                    "log_prob_threshold": log_prob_thr,
                    "condition_on_previous_text": cond_prev,
                    "beam_size": args.beam_size,
                    "detected_language": getattr(info, "language", None),
                    "language_probability": round(float(getattr(info, "language_probability", 0.0)), 4),
                    "elapsed_sec": round(elapsed, 2),
                    "full_text": full_text,
                    "segments": segs_out,
                },
                indent=2,
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )

        m = compute_wer_and_cer(ref["full_text"], full_text, eval_cfg)
        ref_t = [
            TranscriptSegment(i, float(s["start_sec"]), float(s["end_sec"]), s["text"])
            for i, s in enumerate(ref["segments"])
            if s.get("text")
        ]
        gen_t = [
            TranscriptSegment(i, float(s["start_sec"]), float(s["end_sec"]), s["text"])
            for i, s in enumerate(segs_out)
            if s.get("text")
        ]
        ts = evaluate_timestamps(ref_t, gen_t)
        cov = _coverage_metrics(dur, ref["segments"], segs_out)

        gen_words = len(normalize_text(full_text, eval_cfg).split()) if full_text else 0
        ref_words = m["reference_word_count"] or 0
        del_rate = round(m["deletions"] / ref_words, 4) if ref_words > 0 and m["deletions"] is not None else None
        latin_segs = sum(1 for s in segs_out if any("a" <= ch.lower() <= "z" for ch in s["text"]))
        all_words = [w for s in segs_out for w in s["words"]]
        zero_dur_words = sum(1 for w in all_words if w["end_sec"] <= w["start_sec"])

        row = {
            "config_name": args.name,
            "file_stem": stem,
            "subset": ref.get("dataset_type") or "unknown",
            "model": args.model,
            "device": args.device,
            "compute_type": args.compute_type,
            "vad_filter": args.vad_filter,
            "no_speech_threshold": str(no_speech_thr),
            "log_prob_threshold": str(log_prob_thr),
            "condition_on_previous_text": cond_prev,
            "duration_sec": round(dur, 2),
            "elapsed_sec": round(elapsed, 2),
            "rtf": round(elapsed / dur, 4) if dur > 0 else None,
            "segments": len(segs_out),
            "ref_words": ref_words,
            "gen_words": gen_words,
            "wer": m["wer"],
            "cer": m["cer"],
            "substitutions": m["substitutions"],
            "deletions": m["deletions"],
            "insertions": m["insertions"],
            "deletion_rate": del_rate,
            "timestamp_mae_sec": ts.get("timestamp_mae_sec"),
            "timestamp_rmse_sec": ts.get("timestamp_rmse_sec"),
            "timestamp_max_error_sec": ts.get("timestamp_max_error_sec"),
            "compared_segments": ts.get("compared_segments"),
            **cov,
            "latin_leak_segs": latin_segs,
            "zero_dur_words": zero_dur_words,
        }
        rows.append(row)
        print(
            f"  [{args.name}] {stem} ({row['subset']}): WER={row['wer']:.4f} CER={row['cer']:.4f} "
            f"del_rate={del_rate:.1%} cov={row['speech_coverage_pct']:.1f}% ovlp_cov={row['overlap_coverage_pct']:.1f}% "
            f"TS_MAE={row['timestamp_mae_sec']}s elapsed={elapsed:.1f}s (RTF={row['rtf']:.3f})",
            flush=True,
        )

    # Append/replace results for this config_name in experiments.json and experiments.csv
    exp_json = out_dir / "experiments.json"
    existing: list[dict[str, Any]] = []
    if exp_json.exists():
        existing = [r for r in json.loads(exp_json.read_text(encoding="utf-8")) if r.get("config_name") != args.name]
    merged = existing + rows
    exp_json.write_text(json.dumps(merged, indent=2, ensure_ascii=False), encoding="utf-8")

    exp_csv = out_dir / "experiments.csv"
    fieldnames = list(rows[0].keys())
    with exp_csv.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(merged)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
