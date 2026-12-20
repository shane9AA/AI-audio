"""Module 8: Final dataset reporting in JSON and CSV formats."""

from __future__ import annotations

import csv
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .config import PipelineConfig
from .models import (
    ASRResult,
    AudioMetadata,
    ConversionResult,
    DiarizationResult,
    DuplicateReport,
    EvaluationResult,
    QualityResult,
    RecordReport,
    to_plain_dict,
)


DISCLAIMERS = [
    "No missing transcripts, speaker labels, metadata, or licensing approvals are fabricated.",
    "Model recognition, non-matching hashes, or audio fingerprints never prove training-data originality.",
    "No dataset is treated as commercially eligible until verified against Muse's licensing research.",
    "All pipeline modules execute locally; no private recordings are uploaded to third-party APIs.",
]


def _build_duplicate_lookup(dup_report: DuplicateReport | None) -> tuple[dict[str, str], dict[str, set[str]]]:
    group_map: dict[str, str] = {}
    type_map: dict[str, set[str]] = {}
    if dup_report is None:
        return group_map, type_map

    for idx, grp in enumerate(dup_report.exact_groups, start=1):
        gid = f"EXACT_{idx:03d}"
        for fid in grp:
            group_map[fid] = gid
    for idx, grp in enumerate(dup_report.near_duplicate_groups, start=1):
        gid = f"NEAR_{idx:03d}"
        for fid in grp:
            group_map.setdefault(fid, gid)

    for match in dup_report.matches:
        type_map.setdefault(match.file_id_a, set()).add(match.duplicate_type)
        type_map.setdefault(match.file_id_b, set()).add(match.duplicate_type)

    return group_map, type_map


def build_record_reports(
    metadata_list: list[AudioMetadata],
    conversions: dict[str, ConversionResult],
    qualities: dict[str, QualityResult],
    asrs: dict[str, ASRResult],
    diarizations: dict[str, DiarizationResult],
    evaluations: dict[str, EvaluationResult],
    duplicate_report: DuplicateReport | None,
    cfg: PipelineConfig,
) -> list[RecordReport]:
    """Combine outputs from every pipeline module into consolidated record reports."""
    group_map, type_map = _build_duplicate_lookup(duplicate_report)
    records: list[RecordReport] = []

    for meta in metadata_list:
        fid = meta.file_id
        conv = conversions.get(fid)
        qual = qualities.get(fid)
        asr = asrs.get(fid)
        diar = diarizations.get(fid)
        eval_res = evaluations.get(fid)

        rejection_reasons: list[str] = []
        missing_annotations: list[str] = []
        technical_failures: list[str] = []

        if meta.error:
            technical_failures.append(f"ingestion: {meta.error}")
        if conv and conv.status in {"error", "missing_dependency"}:
            technical_failures.append(f"conversion ({conv.status}): {conv.message or ''}".strip())
        if qual and qual.status == "error":
            technical_failures.append(f"quality: {qual.error or 'unknown error'}")
        elif qual and qual.status == "rejected":
            rejection_reasons.extend(qual.issues)
        if asr and asr.status in {"error", "missing_dependency"}:
            technical_failures.append(f"asr ({asr.status}): {asr.message or ''}".strip())
        if diar and diar.status in {"error", "missing_dependency", "auth_required"}:
            technical_failures.append(f"diarization ({diar.status}): {diar.message or ''}".strip())
        if eval_res:
            missing_annotations.extend(eval_res.missing_annotations)
            if eval_res.status == "error":
                technical_failures.append(f"evaluation: {eval_res.message or 'unknown error'}")
            elif eval_res.wer is not None and eval_res.wer > cfg.evaluation.max_wer_fail:
                rejection_reasons.append(f"WER {eval_res.wer:.2%} exceeds fail threshold {cfg.evaluation.max_wer_fail:.0%}.")

        dup_types = sorted(type_map.get(fid, set()))
        if "exact_sha256" in dup_types:
            rejection_reasons.append("Exact SHA-256 duplicate detected in dataset.")

        if cfg.ingestion.require_verified_license_for_accept and not meta.provenance.commercial_rights_verified:
            rejection_reasons.append("Commercial licensing rights not yet verified.")

        # Strictly separate technical eligibility from commercial licensing eligibility
        if meta.error or (qual and qual.status == "error"):
            technical_status = "error"
        elif qual and qual.status == "rejected":
            technical_status = "ineligible"
        elif qual and qual.status == "warning":
            technical_status = "warning"
        elif qual and qual.status == "accepted":
            technical_status = "eligible"
        else:
            technical_status = "unknown"

        prov = meta.provenance
        has_doc_evidence = bool(prov.evidence_url or prov.license_url)
        license_lower = (prov.license or "").strip().lower()
        if any(tok in license_lower for tok in ("noncommercial", "non-commercial", "restricted", "prohibited", "nc")):
            commercial_licensing_status = "restricted"
        elif (
            prov.commercial_rights_verified
            and prov.consent_verified
            and license_lower not in {"", "unknown", "unverified"}
            and has_doc_evidence
        ):
            commercial_licensing_status = "approved"
        elif prov.commercial_rights_verified or (license_lower not in {"", "unknown", "unverified"}):
            commercial_licensing_status = "pending_verification"
        else:
            commercial_licensing_status = "unverified"

        # Determine overall status
        if meta.error or (qual and qual.status == "error"):
            overall_status = "technical_failure"
        elif rejection_reasons:
            overall_status = "rejected"
        elif (
            (qual and qual.status == "warning")
            or technical_failures
            or (eval_res and eval_res.wer is not None and eval_res.wer > cfg.evaluation.max_wer_warn)
            or dup_types
            or commercial_licensing_status != "approved"
        ):
            overall_status = "needs_review"
        else:
            overall_status = "accepted"

        records.append(
            RecordReport(
                file_id=fid,
                file_name=meta.file_name,
                original_path=meta.original_path,
                preserved_path=meta.preserved_path,
                overall_status=overall_status,
                technical_status=technical_status,
                commercial_licensing_status=commercial_licensing_status,
                is_benchmark_eval_split=prov.is_benchmark_eval_split,
                rejection_reasons=rejection_reasons,
                missing_annotations=sorted(set(missing_annotations)),
                technical_failures=technical_failures,
                metadata=meta,
                conversion=conv,
                quality=qual,
                asr=asr,
                diarization=diar,
                evaluation=eval_res,
                duplicate_group_id=group_map.get(fid),
                duplicate_types=dup_types,
            )
        )

    return records


def build_summary(
    record_reports: list[RecordReport],
    duplicate_report: DuplicateReport | None,
    target_hours: float,
) -> dict[str, Any]:
    """Compute dataset-level summary statistics."""
    status_counts = Counter(r.overall_status for r in record_reports)
    technical_counts = Counter(r.technical_status for r in record_reports)
    licensing_counts = Counter(r.commercial_licensing_status for r in record_reports)
    quality_counts = Counter(r.quality.status if r.quality else "not_run" for r in record_reports)
    license_counts = Counter(r.metadata.provenance.license if r.metadata else "unknown" for r in record_reports)
    commercial_verified_count = sum(
        1 for r in record_reports if r.commercial_licensing_status == "approved"
    )

    total_duration_sec = sum(
        float(r.metadata.duration_sec)
        for r in record_reports
        if r.metadata and r.metadata.duration_sec is not None
    )
    accepted_duration_sec = sum(
        float(r.metadata.duration_sec)
        for r in record_reports
        if r.technical_status in {"eligible", "warning"}
        and "exact_sha256" not in r.duplicate_types
        and r.metadata
        and r.metadata.duration_sec is not None
    )
    commercially_approved_duration_sec = sum(
        float(r.metadata.duration_sec)
        for r in record_reports
        if r.technical_status in {"eligible", "warning"}
        and r.commercial_licensing_status == "approved"
        and "exact_sha256" not in r.duplicate_types
        and r.metadata
        and r.metadata.duration_sec is not None
    )

    missing_annotation_files = [r.file_id for r in record_reports if r.missing_annotations]
    technical_failure_files = [r.file_id for r in record_reports if r.technical_failures]
    wer_values = [r.evaluation.wer for r in record_reports if r.evaluation and r.evaluation.wer is not None]

    target_sec = target_hours * 3600.0
    return {
        "total_recordings": len(record_reports),
        "accepted": status_counts.get("accepted", 0),
        "needs_review": status_counts.get("needs_review", 0),
        "rejected": status_counts.get("rejected", 0),
        "technical_failure": status_counts.get("technical_failure", 0),
        "technical_eligibility_breakdown": dict(technical_counts),
        "commercial_licensing_breakdown": dict(licensing_counts),
        "quality_status_breakdown": dict(quality_counts),
        "total_duration_sec": round(total_duration_sec, 2),
        "total_duration_hours": round(total_duration_sec / 3600.0, 4),
        "usable_duration_sec": round(accepted_duration_sec, 2),
        "usable_duration_hours": round(accepted_duration_sec / 3600.0, 4),
        "commercially_approved_duration_sec": round(commercially_approved_duration_sec, 2),
        "commercially_approved_duration_hours": round(commercially_approved_duration_sec / 3600.0, 4),
        "target_duration_hours": target_hours,
        "meets_target_duration_technical": accepted_duration_sec >= target_sec and target_sec > 0,
        "meets_target_duration_commercial": commercially_approved_duration_sec >= target_sec and target_sec > 0,
        "target_progress_pct": round((total_duration_sec / target_sec * 100.0) if target_sec > 0 else 0.0, 2),
        "benchmark_eval_split_count": sum(1 for r in record_reports if r.is_benchmark_eval_split),
        "mean_wer": round(sum(wer_values) / len(wer_values), 4) if wer_values else None,
        "files_with_missing_annotations": len(missing_annotation_files),
        "files_with_technical_failures": len(technical_failure_files),
        "exact_duplicate_groups": len(duplicate_report.exact_groups) if duplicate_report else 0,
        "near_duplicate_groups": len(duplicate_report.near_duplicate_groups) if duplicate_report else 0,
        "license_breakdown": dict(license_counts),
        "commercial_rights_verified_count": commercial_verified_count,
        "commercial_rights_unverified_count": len(record_reports) - commercial_verified_count,
    }


def write_reports(
    record_reports: list[RecordReport],
    duplicate_report: DuplicateReport | None,
    reports_dir: str | Path,
    cfg: PipelineConfig,
) -> dict[str, str]:
    """Write consolidated JSON report and CSV summaries to `reports_dir`."""
    out_dir = Path(reports_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    base = cfg.reporting.report_basename
    written: dict[str, str] = {}

    summary = build_summary(record_reports, duplicate_report, cfg.reporting.dataset_target_hours)
    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "pipeline_version": "0.1.0",
        "disclaimers": DISCLAIMERS,
        "summary": summary,
        "duplicates": to_plain_dict(duplicate_report) if duplicate_report else None,
        "records": [to_plain_dict(r) for r in record_reports],
    }

    if cfg.reporting.write_json:
        json_path = out_dir / f"{base}.json"
        with json_path.open("w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, ensure_ascii=False)
        written["json"] = str(json_path)

    if cfg.reporting.write_csv:
        csv_path = out_dir / f"{base}.csv"
        fieldnames = [
            "file_id",
            "file_name",
            "source",
            "overall_status",
            "technical_status",
            "commercial_licensing_status",
            "is_benchmark_eval_split",
            "quality_status",
            "duration_sec",
            "sample_rate_hz",
            "bit_depth",
            "channels",
            "codec",
            "clipping_ratio",
            "snr_db",
            "noise_floor_dbfs",
            "silence_ratio",
            "conversion_status",
            "asr_status",
            "detected_language",
            "diarization_status",
            "num_speakers",
            "overlap_duration_sec",
            "evaluation_status",
            "wer",
            "cer",
            "speaker_attribution_accuracy",
            "timestamp_mae_sec",
            "duplicate_group_id",
            "duplicate_types",
            "license",
            "commercial_rights_verified",
            "sha256",
            "missing_annotations",
            "technical_failures",
            "rejection_reasons",
        ]
        with csv_path.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for r in record_reports:
                m = r.metadata
                q = r.quality.metrics if r.quality else None
                writer.writerow(
                    {
                        "file_id": r.file_id,
                        "file_name": r.file_name,
                        "source": m.provenance.source if m else "unknown",
                        "overall_status": r.overall_status,
                        "technical_status": r.technical_status,
                        "commercial_licensing_status": r.commercial_licensing_status,
                        "is_benchmark_eval_split": r.is_benchmark_eval_split,
                        "quality_status": r.quality.status if r.quality else "",
                        "duration_sec": q.duration_sec if q and q.duration_sec is not None else (m.duration_sec if m else ""),
                        "sample_rate_hz": q.sample_rate_hz if q and q.sample_rate_hz is not None else (m.sample_rate_hz if m else ""),
                        "bit_depth": q.bit_depth if q and q.bit_depth is not None else (m.bit_depth if m else ""),
                        "channels": q.channels if q and q.channels is not None else (m.channels if m else ""),
                        "codec": q.codec if q and q.codec else (m.codec if m else ""),
                        "clipping_ratio": q.clipping_ratio if q and q.clipping_ratio is not None else "",
                        "snr_db": q.snr_db if q and q.snr_db is not None else "",
                        "noise_floor_dbfs": q.noise_floor_dbfs if q and q.noise_floor_dbfs is not None else "",
                        "silence_ratio": q.silence_ratio if q and q.silence_ratio is not None else "",
                        "conversion_status": r.conversion.status if r.conversion else "",
                        "asr_status": r.asr.status if r.asr else "",
                        "detected_language": r.asr.detected_language if r.asr and r.asr.detected_language else "",
                        "diarization_status": r.diarization.status if r.diarization else "",
                        "num_speakers": r.diarization.num_speakers if r.diarization and r.diarization.num_speakers is not None else "",
                        "overlap_duration_sec": r.diarization.overlap_duration_sec if r.diarization and r.diarization.overlap_duration_sec is not None else "",
                        "evaluation_status": r.evaluation.status if r.evaluation else "",
                        "wer": r.evaluation.wer if r.evaluation and r.evaluation.wer is not None else "",
                        "cer": r.evaluation.cer if r.evaluation and r.evaluation.cer is not None else "",
                        "speaker_attribution_accuracy": (
                            r.evaluation.speaker_attribution_accuracy
                            if r.evaluation and r.evaluation.speaker_attribution_accuracy is not None
                            else ""
                        ),
                        "timestamp_mae_sec": (
                            r.evaluation.timestamp_mae_sec
                            if r.evaluation and r.evaluation.timestamp_mae_sec is not None
                            else ""
                        ),
                        "duplicate_group_id": r.duplicate_group_id or "",
                        "duplicate_types": "; ".join(r.duplicate_types),
                        "license": m.provenance.license if m else "unknown",
                        "commercial_rights_verified": m.provenance.commercial_rights_verified if m else False,
                        "sha256": m.sha256 if m else "",
                        "missing_annotations": "; ".join(r.missing_annotations),
                        "technical_failures": "; ".join(r.technical_failures),
                        "rejection_reasons": "; ".join(r.rejection_reasons),
                    }
                )
        written["csv"] = str(csv_path)

        # Duplicates CSV
        dup_csv = out_dir / "duplicates_report.csv"
        with dup_csv.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(
                f,
                fieldnames=[
                    "file_id_a",
                    "file_id_b",
                    "duplicate_type",
                    "similarity_score",
                    "fingerprint_jaccard",
                    "embedding_cosine",
                    "duration_diff_sec",
                    "details",
                ],
            )
            writer.writeheader()
            if duplicate_report:
                for match in duplicate_report.matches:
                    writer.writerow(to_plain_dict(match))
        written["duplicates_csv"] = str(dup_csv)

        # Technical failures CSV
        fail_csv = out_dir / "technical_failures.csv"
        with fail_csv.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["file_id", "overall_status", "failure"])
            writer.writeheader()
            for r in record_reports:
                for fail in r.technical_failures:
                    writer.writerow({"file_id": r.file_id, "overall_status": r.overall_status, "failure": fail})
        written["failures_csv"] = str(fail_csv)

    return written
