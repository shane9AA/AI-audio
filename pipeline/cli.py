"""CLI entrypoint for running individual pipeline modules or the full end-to-end flow."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from .asr import transcribe_audio
from .config import PipelineConfig, load_config
from .conversion import convert_audio_file
from .diarization import diarize_audio
from .duplicates import detect_duplicates
from .evaluation import evaluate_recording
from .ingestion import ingest_dataset
from .models import (
    ASRResult,
    AudioMetadata,
    ConversionResult,
    DiarizationResult,
    EvaluationResult,
    ProvenanceInfo,
    QualityResult,
    to_plain_dict,
)
from .quality import validate_audio_quality
from .reporting import build_record_reports, build_summary, write_reports


def _load_manifest(manifest_path: Path) -> list[AudioMetadata]:
    if not manifest_path.exists():
        raise FileNotFoundError(
            f"Manifest not found at {manifest_path}. Run `ingest` or `run --input <dir>` first."
        )
    with manifest_path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    records: list[AudioMetadata] = []
    valid_meta = set(AudioMetadata.__dataclass_fields__.keys()) - {"provenance"}
    valid_prov = set(ProvenanceInfo.__dataclass_fields__.keys())
    for raw in data.get("records") or []:
        prov_raw = raw.get("provenance") or {}
        prov = ProvenanceInfo(**{k: v for k, v in prov_raw.items() if k in valid_prov})
        meta_kwargs = {k: v for k, v in raw.items() if k in valid_meta}
        records.append(AudioMetadata(**meta_kwargs, provenance=prov))
    return records


def run_pipeline(
    cfg: PipelineConfig,
    input_dir: str | Path | None = None,
    base_dir: Path | None = None,
    run_conversion: bool = True,
    run_quality: bool = True,
    run_asr: bool = True,
    run_diarization: bool = True,
    run_evaluation: bool = True,
    run_duplicates: bool = True,
) -> dict[str, Any]:
    """Execute the full pipeline end-to-end and return summary + report paths."""
    root = base_dir if base_dir is not None else Path.cwd()
    raw_dir = cfg.resolve_path(cfg.paths.raw_audio_dir, root)
    proc_dir = cfg.resolve_path(cfg.paths.processed_audio_dir, root)
    gen_dir = cfg.resolve_path(cfg.paths.generated_transcripts_dir, root)
    diar_dir = cfg.resolve_path(cfg.paths.diarized_transcripts_dir, root)
    ref_dir = cfg.resolve_path(cfg.paths.reference_transcripts_dir, root)
    reports_dir = cfg.resolve_path(cfg.paths.reports_dir, root)
    manifest_path = cfg.resolve_path(cfg.paths.manifest_file, root)

    src_dir = Path(input_dir).resolve() if input_dir is not None else raw_dir
    records = ingest_dataset(src_dir, cfg, base_dir=root) if input_dir is not None or not manifest_path.exists() else _load_manifest(manifest_path)

    conversions: dict[str, ConversionResult] = {}
    qualities: dict[str, QualityResult] = {}
    asrs: dict[str, ASRResult] = {}
    diarizations: dict[str, DiarizationResult] = {}
    evaluations: dict[str, EvaluationResult] = {}
    audio_overrides: dict[str, str] = {}

    for rec in records:
        if run_quality:
            qualities[rec.file_id] = validate_audio_quality(rec, cfg.quality)
        if run_conversion:
            conv = convert_audio_file(rec, proc_dir, cfg.conversion)
            conversions[rec.file_id] = conv
            if conv.output_path and conv.status in {"converted", "skipped_exists"}:
                audio_overrides[rec.file_id] = conv.output_path

    for rec in records:
        analysis_audio = audio_overrides.get(rec.file_id, rec.preserved_path)
        if run_asr:
            asrs[rec.file_id] = transcribe_audio(rec.file_id, analysis_audio, gen_dir, cfg.asr)
        if run_diarization:
            diarizations[rec.file_id] = diarize_audio(rec.file_id, analysis_audio, diar_dir, cfg.diarization)
        if run_evaluation:
            evaluations[rec.file_id] = evaluate_recording(
                rec.file_id, ref_dir, asrs.get(rec.file_id), diarizations.get(rec.file_id), cfg.evaluation
            )

    dup_report = detect_duplicates(records, cfg.duplicates, audio_path_overrides=audio_overrides) if run_duplicates else None
    record_reports = build_record_reports(records, conversions, qualities, asrs, diarizations, evaluations, dup_report, cfg)
    written = write_reports(record_reports, dup_report, reports_dir, cfg)
    summary = build_summary(record_reports, dup_report, cfg.reporting.dataset_target_hours)
    return {"summary": summary, "reports": written, "manifest": str(manifest_path)}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="audio-pipeline",
        description="Automated multilingual, multi-speaker audio dataset validation and evaluation pipeline.",
    )
    parser.add_argument("--config", default="config/default.yaml", help="Path to YAML configuration file.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_ingest = sub.add_parser("ingest", help="Discover audio files, compute SHA-256, and extract metadata.")
    p_ingest.add_argument("--input", required=True, help="Directory or audio file to ingest.")

    p_val = sub.add_parser("validate", help="Run audio quality validation on ingested manifest.")
    p_val.add_argument("--output", default=None, help="Optional JSON output path.")

    p_conv = sub.add_parser("convert", help="Convert ingested audio files using FFmpeg (preserving originals).")
    p_conv.add_argument("--output", default=None, help="Optional JSON output path.")

    p_asr = sub.add_parser("transcribe", help="Run local multilingual ASR with faster-whisper.")
    p_asr.add_argument("--model-size", default=None, help="Override Whisper model size.")
    p_asr.add_argument("--device", default=None, help="Override device (auto|cpu|cuda).")
    p_asr.add_argument("--language", default=None, help="Optional language hint (e.g., en, es, hi).")

    p_diar = sub.add_parser("diarize", help="Run local speaker diarization with pyannote.audio.")
    p_diar.add_argument("--device", default=None, help="Override device (auto|cpu|cuda).")

    p_eval = sub.add_parser("evaluate", help="Compare generated transcripts/diarizations against references.")
    p_eval.add_argument("--output", default=None, help="Optional JSON output path.")

    p_dedup = sub.add_parser("dedupe", help="Detect exact SHA-256 and near-duplicate audio files.")
    p_dedup.add_argument("--output", default=None, help="Optional JSON output path.")

    p_run = sub.add_parser("run", help="Run the full pipeline end-to-end and write JSON/CSV reports.")
    p_run.add_argument("--input", default=None, help="Input directory containing source audio files.")
    p_run.add_argument("--skip-convert", action="store_true")
    p_run.add_argument("--skip-asr", action="store_true")
    p_run.add_argument("--skip-diarize", action="store_true")
    p_run.add_argument("--skip-eval", action="store_true")
    p_run.add_argument("--skip-dedupe", action="store_true")
    p_run.add_argument("--device", default=None, help="Override ASR/diarization device.")
    p_run.add_argument("--model-size", default=None, help="Override Whisper model size.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    cfg_path = Path(args.config)
    cfg = load_config(cfg_path) if cfg_path.exists() else PipelineConfig()
    root = Path.cwd()

    if args.command == "ingest":
        records = ingest_dataset(args.input, cfg, base_dir=root)
        print(json.dumps({"ingested": len(records), "manifest": str(cfg.resolve_path(cfg.paths.manifest_file, root))}, indent=2))
        return 0

    if args.command == "validate":
        records = _load_manifest(cfg.resolve_path(cfg.paths.manifest_file, root))
        results = [to_plain_dict(validate_audio_quality(r, cfg.quality)) for r in records]
        text = json.dumps(results, indent=2, ensure_ascii=False)
        if args.output:
            Path(args.output).write_text(text, encoding="utf-8")
        else:
            print(text)
        return 0

    if args.command == "convert":
        records = _load_manifest(cfg.resolve_path(cfg.paths.manifest_file, root))
        proc_dir = cfg.resolve_path(cfg.paths.processed_audio_dir, root)
        results = [to_plain_dict(convert_audio_file(r, proc_dir, cfg.conversion)) for r in records]
        text = json.dumps(results, indent=2, ensure_ascii=False)
        if args.output:
            Path(args.output).write_text(text, encoding="utf-8")
        else:
            print(text)
        return 0

    if args.command == "transcribe":
        if args.model_size:
            cfg.asr.model_size = args.model_size
        if args.device:
            cfg.asr.device = args.device
        if args.language:
            cfg.asr.language = args.language
        records = _load_manifest(cfg.resolve_path(cfg.paths.manifest_file, root))
        gen_dir = cfg.resolve_path(cfg.paths.generated_transcripts_dir, root)
        results = [to_plain_dict(transcribe_audio(r.file_id, r.preserved_path, gen_dir, cfg.asr)) for r in records]
        print(json.dumps(results, indent=2, ensure_ascii=False))
        return 0

    if args.command == "diarize":
        if args.device:
            cfg.diarization.device = args.device
        records = _load_manifest(cfg.resolve_path(cfg.paths.manifest_file, root))
        diar_dir = cfg.resolve_path(cfg.paths.diarized_transcripts_dir, root)
        results = [to_plain_dict(diarize_audio(r.file_id, r.preserved_path, diar_dir, cfg.diarization)) for r in records]
        print(json.dumps(results, indent=2, ensure_ascii=False))
        return 0

    if args.command == "evaluate":
        records = _load_manifest(cfg.resolve_path(cfg.paths.manifest_file, root))
        ref_dir = cfg.resolve_path(cfg.paths.reference_transcripts_dir, root)
        results = [to_plain_dict(evaluate_recording(r.file_id, ref_dir, None, None, cfg.evaluation)) for r in records]
        text = json.dumps(results, indent=2, ensure_ascii=False)
        if args.output:
            Path(args.output).write_text(text, encoding="utf-8")
        else:
            print(text)
        return 0

    if args.command == "dedupe":
        records = _load_manifest(cfg.resolve_path(cfg.paths.manifest_file, root))
        report = detect_duplicates(records, cfg.duplicates)
        text = json.dumps(to_plain_dict(report), indent=2, ensure_ascii=False)
        if args.output:
            Path(args.output).write_text(text, encoding="utf-8")
        else:
            print(text)
        return 0

    if args.command == "run":
        if args.device:
            cfg.asr.device = args.device
            cfg.diarization.device = args.device
        if args.model_size:
            cfg.asr.model_size = args.model_size
        out = run_pipeline(
            cfg,
            input_dir=args.input,
            base_dir=root,
            run_conversion=not args.skip_convert,
            run_quality=True,
            run_asr=not args.skip_asr,
            run_diarization=not args.skip_diarize,
            run_evaluation=not args.skip_eval,
            run_duplicates=not args.skip_dedupe,
        )
        print(json.dumps(out, indent=2, ensure_ascii=False))
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
