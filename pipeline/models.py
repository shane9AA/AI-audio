"""Shared data models for the Audio Intelligence & Validation Pipeline."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


def to_plain_dict(obj: Any) -> Any:
    """Recursively convert dataclasses and tuples into JSON-serializable structures."""
    if hasattr(obj, "__dataclass_fields__"):
        return {k: to_plain_dict(v) for k, v in asdict(obj).items()}
    if isinstance(obj, dict):
        return {str(k): to_plain_dict(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [to_plain_dict(v) for v in obj]
    return obj


@dataclass
class ProvenanceInfo:
    """Tracks origin, licensing, consent, and review status without assuming rights."""

    source: str = "unknown"
    source_url: str | None = None
    dataset_name: str | None = None
    license: str = "unknown"
    license_url: str | None = None
    commercial_rights_verified: bool = False
    consent_verified: bool = False
    redistribution_allowed: bool = False
    contains_pii: bool | None = None
    language_hint: str | None = None
    expected_speakers: int | None = None
    is_benchmark_eval_split: bool = False
    contamination_notes: str | None = None
    evidence_url: str | None = None
    reviewer: str | None = None
    reviewed_at: str | None = None
    review_notes: str = "Unverified — pending Muse licensing research review."


@dataclass
class AudioMetadata:
    """Extracted technical metadata for an audio recording."""

    file_id: str
    file_name: str
    original_path: str
    preserved_path: str
    extension: str
    file_size_bytes: int
    sha256: str
    duration_sec: float | None = None
    sample_rate_hz: int | None = None
    bit_depth: int | None = None
    channels: int | None = None
    codec: str | None = None
    container_format: str | None = None
    bitrate_bps: int | None = None
    metadata_source: str = "unknown"
    tags: dict[str, str] = field(default_factory=dict)
    ingested_at: str = ""
    provenance: ProvenanceInfo = field(default_factory=ProvenanceInfo)
    error: str | None = None


@dataclass
class ConversionResult:
    """Outcome of converting an audio recording with FFmpeg."""

    file_id: str
    source_path: str
    output_path: str | None
    status: str  # converted | skipped_exists | skipped_disabled | missing_dependency | error
    target_sample_rate: int
    target_channels: int
    target_codec: str
    ffmpeg_binary: str | None = None
    message: str | None = None


@dataclass
class SilenceSegment:
    """Detected silence interval in seconds."""

    start_sec: float
    end_sec: float
    duration_sec: float


@dataclass
class QualityMetrics:
    """Measured acoustic and technical quality metrics."""

    duration_sec: float | None = None
    sample_rate_hz: int | None = None
    bit_depth: int | None = None
    channels: int | None = None
    codec: str | None = None
    peak_amplitude: float | None = None
    peak_dbfs: float | None = None
    rms_dbfs: float | None = None
    clipped_samples: int | None = None
    total_samples: int | None = None
    clipping_ratio: float | None = None
    noise_floor_dbfs: float | None = None
    signal_level_dbfs: float | None = None
    snr_db: float | None = None
    silence_ratio: float | None = None
    silence_segments: list[SilenceSegment] = field(default_factory=list)
    dc_offset: float | None = None


@dataclass
class QualityCheck:
    """Individual validation check result."""

    name: str
    status: str  # pass | warn | fail | unknown
    value: Any = None
    threshold: Any = None
    message: str = ""


@dataclass
class QualityResult:
    """Overall technical quality validation outcome for a recording."""

    file_id: str
    status: str  # accepted | warning | rejected | error
    metrics: QualityMetrics = field(default_factory=QualityMetrics)
    checks: list[QualityCheck] = field(default_factory=list)
    issues: list[str] = field(default_factory=list)
    error: str | None = None


@dataclass
class WordTimestamp:
    """Word-level timestamp produced by ASR."""

    word: str
    start_sec: float
    end_sec: float
    probability: float | None = None


@dataclass
class TranscriptSegment:
    """Timestamped ASR segment."""

    id: int
    start_sec: float
    end_sec: float
    text: str
    language: str | None = None
    avg_logprob: float | None = None
    no_speech_prob: float | None = None
    words: list[WordTimestamp] = field(default_factory=list)


@dataclass
class ASRResult:
    """Outcome of local multilingual speech recognition."""

    file_id: str
    status: str  # completed | skipped_disabled | missing_dependency | error
    audio_path: str
    backend: str
    model_size: str
    detected_language: str | None = None
    language_probability: float | None = None
    full_text: str | None = None
    segments: list[TranscriptSegment] = field(default_factory=list)
    output_json: str | None = None
    output_srt: str | None = None
    output_txt: str | None = None
    message: str | None = None


@dataclass
class SpeakerSegment:
    """Speaker-level diarization interval."""

    speaker_id: str
    start_sec: float
    end_sec: float
    duration_sec: float


@dataclass
class SpeakerTransition:
    """Transition between consecutive speaker turns."""

    from_speaker: str
    to_speaker: str
    time_sec: float
    gap_sec: float  # negative means overlap


@dataclass
class OverlapSegment:
    """Detected interval with two or more concurrent speakers."""

    start_sec: float
    end_sec: float
    duration_sec: float
    speakers: list[str] = field(default_factory=list)


@dataclass
class DiarizationResult:
    """Outcome of local speaker diarization."""

    file_id: str
    status: str  # completed | skipped_disabled | missing_dependency | auth_required | error
    audio_path: str
    backend: str
    model_name: str
    num_speakers: int | None = None
    speaker_ids: list[str] = field(default_factory=list)
    segments: list[SpeakerSegment] = field(default_factory=list)
    transitions: list[SpeakerTransition] = field(default_factory=list)
    overlaps: list[OverlapSegment] = field(default_factory=list)
    overlap_duration_sec: float | None = None
    output_json: str | None = None
    output_rttm: str | None = None
    message: str | None = None


@dataclass
class EvaluationResult:
    """Transcript, speaker attribution, and timestamp accuracy evaluation."""

    file_id: str
    status: str  # completed | partial | missing_reference | missing_prediction | skipped_disabled | error
    reference_path: str | None = None
    wer: float | None = None
    cer: float | None = None
    substitutions: int | None = None
    deletions: int | None = None
    insertions: int | None = None
    reference_word_count: int | None = None
    speaker_attribution_accuracy: float | None = None
    diarization_error_rate_proxy: float | None = None
    missed_speech_ratio: float | None = None
    false_alarm_ratio: float | None = None
    speaker_confusion_ratio: float | None = None
    speaker_mapping: dict[str, str] = field(default_factory=dict)
    timestamp_mae_sec: float | None = None
    timestamp_rmse_sec: float | None = None
    timestamp_max_error_sec: float | None = None
    compared_segments: int | None = None
    missing_annotations: list[str] = field(default_factory=list)
    message: str | None = None


@dataclass
class DuplicateMatch:
    """Pairwise exact or near-duplicate relationship between two recordings."""

    file_id_a: str
    file_id_b: str
    duplicate_type: str  # exact_sha256 | near_fingerprint | near_similarity
    similarity_score: float
    fingerprint_jaccard: float | None = None
    embedding_cosine: float | None = None
    duration_diff_sec: float | None = None
    details: str = ""


@dataclass
class DuplicateReport:
    """Dataset-wide duplicate and near-duplicate analysis."""

    status: str  # completed | skipped_disabled | error
    total_files_analyzed: int = 0
    exact_groups: list[list[str]] = field(default_factory=list)
    near_duplicate_groups: list[list[str]] = field(default_factory=list)
    matches: list[DuplicateMatch] = field(default_factory=list)
    fpcalc_available: bool = False
    disclaimer: str = (
        "Duplicate and fingerprint matching identifies exact or acoustically similar audio "
        "within the dataset only. Model recognition or non-matching hashes never prove "
        "training-data originality or authorship."
    )
    errors: list[dict[str, str]] = field(default_factory=list)


@dataclass
class RecordReport:
    """Consolidated per-recording pipeline record for final JSON/CSV reports."""

    file_id: str
    file_name: str
    original_path: str
    preserved_path: str
    overall_status: str  # accepted | rejected | needs_review | technical_failure
    technical_status: str = "unknown"  # eligible | warning | ineligible | error
    commercial_licensing_status: str = "unverified"  # approved | pending_verification | unverified | restricted
    is_benchmark_eval_split: bool = False
    rejection_reasons: list[str] = field(default_factory=list)
    missing_annotations: list[str] = field(default_factory=list)
    technical_failures: list[str] = field(default_factory=list)
    metadata: AudioMetadata | None = None
    conversion: ConversionResult | None = None
    quality: QualityResult | None = None
    asr: ASRResult | None = None
    diarization: DiarizationResult | None = None
    evaluation: EvaluationResult | None = None
    duplicate_group_id: str | None = None
    duplicate_types: list[str] = field(default_factory=list)
