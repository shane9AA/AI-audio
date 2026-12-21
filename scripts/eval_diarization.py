"""Overlap-aware speaker diarization evaluator (DER) for Phase 4.

Supports:
1. Built-in multi-speaker frame-grid DER (missed speech, false alarm, speaker confusion,
   with permutation-invariant Hungarian speaker mapping) — requires no extra packages.
2. Optional `pyannote.metrics.diarization.DiarizationErrorRate` (strict overlap-aware
   collar=0.0, skip_overlap=False AND collar=0.25, skip_overlap=True) when installed.

Never fabricates predictions: if diarization outputs under `transcripts/diarized/` do not
exist for a recording, reports status=`missing_prediction` explicitly.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from pipeline.evaluation import evaluate_speaker_attribution  # noqa: E402
from pipeline.models import SpeakerSegment  # noqa: E402


def _load_segments_from_json(path: Path) -> list[SpeakerSegment]:
    data = json.loads(path.read_text(encoding="utf-8"))
    segs: list[SpeakerSegment] = []
    for item in data.get("segments") or []:
        spk = item.get("speaker_id") or item.get("speaker")
        start = float(item.get("start_sec", item.get("start", 0.0)))
        end = float(item.get("end_sec", item.get("end", start)))
        if spk and end > start:
            segs.append(SpeakerSegment(str(spk), start, end, end - start))
    return segs


def _pyannote_der(ref_segs: list[SpeakerSegment], hyp_segs: list[SpeakerSegment]) -> dict[str, Any]:
    try:
        from pyannote.core import Annotation, Segment  # type: ignore
        from pyannote.metrics.diarization import DiarizationErrorRate  # type: ignore
    except ImportError:
        return {"pyannote_metrics_available": False}

    ref_ann = Annotation()
    for s in ref_segs:
        ref_ann[Segment(s.start_sec, s.end_sec)] = s.speaker_id
    hyp_ann = Annotation()
    for s in hyp_segs:
        hyp_ann[Segment(s.start_sec, s.end_sec)] = s.speaker_id

    strict = DiarizationErrorRate(collar=0.0, skip_overlap=False)
    forgiving = DiarizationErrorRate(collar=0.25, skip_overlap=True)
    return {
        "pyannote_metrics_available": True,
        "pyannote_der_overlap_aware": round(float(strict(ref_ann, hyp_ann)), 4),
        "pyannote_der_collar25_no_overlap": round(float(forgiving(ref_ann, hyp_ann)), 4),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ref-dir", default="transcripts/reference")
    parser.add_argument("--hyp-dir", default="transcripts/diarized")
    parser.add_argument("--output-json", default="reports/phase4/diarization_eval.json")
    parser.add_argument("--output-csv", default="reports/phase4/diarization_eval.csv")
    args = parser.parse_args()

    ref_dir = Path(args.ref_dir)
    hyp_dir = Path(args.hyp_dir)
    rows: list[dict[str, Any]] = []

    for ref_path in sorted(ref_dir.glob("*.json")):
        stem = ref_path.stem
        hyp_path = hyp_dir / f"{stem}.json"
        if not hyp_path.exists():
            rows.append(
                {
                    "recording": stem,
                    "status": "missing_prediction",
                    "der_overlap_aware": None,
                    "missed_speech_ratio": None,
                    "false_alarm_ratio": None,
                    "speaker_confusion_ratio": None,
                    "speaker_attribution_accuracy": None,
                    "note": "No diarized output file present (requires pyannote.audio + HF_TOKEN).",
                }
            )
            continue

        ref_segs = _load_segments_from_json(ref_path)
        hyp_segs = _load_segments_from_json(hyp_path)
        m = evaluate_speaker_attribution(ref_segs, hyp_segs, frame_ms=100.0)
        pm = _pyannote_der(ref_segs, hyp_segs)
        rows.append(
            {
                "recording": stem,
                "status": "completed",
                "der_overlap_aware": m.get("diarization_error_rate_proxy"),
                "missed_speech_ratio": m.get("missed_speech_ratio"),
                "false_alarm_ratio": m.get("false_alarm_ratio"),
                "speaker_confusion_ratio": m.get("speaker_confusion_ratio"),
                "speaker_attribution_accuracy": m.get("speaker_attribution_accuracy"),
                **pm,
            }
        )

    out_json = Path(args.output_json)
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")

    out_csv = Path(args.output_csv)
    fieldnames = sorted({k for r in rows for k in r.keys()})
    with out_csv.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)

    completed = sum(1 for r in rows if r["status"] == "completed")
    print(f"Evaluated diarization: {completed}/{len(rows)} completed, {len(rows)-completed} missing_prediction -> {out_json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
