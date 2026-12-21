"""Configuration loading and validation for the Audio Intelligence pipeline."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml


@dataclass
class PathsConfig:
    raw_audio_dir: str = "audio/raw"
    processed_audio_dir: str = "audio/processed"
    generated_transcripts_dir: str = "transcripts/generated"
    diarized_transcripts_dir: str = "transcripts/diarized"
    reference_transcripts_dir: str = "transcripts/reference"
    metadata_dir: str = "metadata"
    reports_dir: str = "reports"
    manifest_file: str = "metadata/manifest.json"
    provenance_file: str = "metadata/provenance.json"


@dataclass
class IngestionConfig:
    supported_extensions: list[str] = field(default_factory=lambda: [".wav", ".flac", ".mp3"])
    copy_to_raw: bool = False
    set_readonly_on_copy: bool = True
    use_ffprobe: bool = True
    default_license: str = "unknown"
    require_verified_license_for_accept: bool = False


@dataclass
class ConversionConfig:
    enabled: bool = True
    target_format: str = "wav"
    target_codec: str = "pcm_s16le"
    target_sample_rate: int = 16000
    target_channels: int = 1
    overwrite: bool = False
    preserve_originals: bool = True


@dataclass
class QualityConfig:
    min_sample_rate_hz: int = 16000
    preferred_sample_rate_hz: int = 16000
    allowed_bit_depths: list[int] = field(default_factory=lambda: [16, 24, 32])
    allow_unknown_bit_depth_for_lossy: bool = True
    allowed_channels: list[int] = field(default_factory=lambda: [1, 2])
    allowed_codecs: list[str] = field(
        default_factory=lambda: [
            "pcm_s16le",
            "pcm_s24le",
            "pcm_s32le",
            "pcm_f32le",
            "flac",
            "mp3",
        ]
    )
    min_duration_sec: float = 1.0
    max_duration_sec: float = 7200.0
    clipping_threshold: float = 0.999
    max_clipping_ratio_warn: float = 0.0005
    max_clipping_ratio_fail: float = 0.01
    silence_db_threshold: float = -40.0
    min_silence_duration_sec: float = 0.5
    max_silence_ratio_warn: float = 0.60
    max_silence_ratio_fail: float = 0.90
    min_snr_db_warn: float = 10.0
    min_snr_db_fail: float = 3.0
    analysis_frame_ms: float = 25.0
    analysis_hop_ms: float = 10.0


@dataclass
class ASRConfig:
    enabled: bool = True
    backend: str = "faster-whisper"
    model_size: str = "base"
    device: str = "auto"
    compute_type: str = "int8"
    language: str | None = None
    beam_size: int = 5
    vad_filter: bool = True
    word_timestamps: bool = True
    local_files_only: bool = False
    no_speech_threshold: float | None = 0.6
    log_prob_threshold: float | None = -1.0
    condition_on_previous_text: bool = True
    export_srt: bool = True
    export_txt: bool = True


@dataclass
class DiarizationConfig:
    enabled: bool = True
    backend: str = "pyannote.audio"
    model_name: str = "pyannote/speaker-diarization-3.1"
    local_model_path: str | None = None
    hf_token_env: str = "HF_TOKEN"
    device: str = "auto"
    min_speakers: int | None = None
    max_speakers: int | None = None
    overlap_min_duration_sec: float = 0.05
    export_rttm: bool = True


@dataclass
class EvaluationConfig:
    enabled: bool = True
    lowercase: bool = True
    strip_punctuation: bool = True
    collapse_whitespace: bool = True
    speaker_collar_sec: float = 0.25
    timestamp_frame_ms: float = 100.0
    max_wer_warn: float = 0.25
    max_wer_fail: float = 0.50


@dataclass
class DuplicatesConfig:
    enabled: bool = True
    exact_sha256: bool = True
    audio_fingerprint: bool = True
    similarity_check: bool = True
    sample_rate_hz: int = 16000
    fingerprint_n_fft: int = 1024
    fingerprint_hop_length: int = 512
    fingerprint_top_peaks_per_frame: int = 3
    fingerprint_fan_value: int = 5
    fingerprint_jaccard_threshold: float = 0.25
    embedding_cosine_threshold: float = 0.95
    min_duration_diff_ratio: float = 0.20


@dataclass
class ReportingConfig:
    write_json: bool = True
    write_csv: bool = True
    report_basename: str = "pipeline_report"
    dataset_target_hours: float = 2.0


@dataclass
class PipelineConfig:
    paths: PathsConfig = field(default_factory=PathsConfig)
    ingestion: IngestionConfig = field(default_factory=IngestionConfig)
    conversion: ConversionConfig = field(default_factory=ConversionConfig)
    quality: QualityConfig = field(default_factory=QualityConfig)
    asr: ASRConfig = field(default_factory=ASRConfig)
    diarization: DiarizationConfig = field(default_factory=DiarizationConfig)
    evaluation: EvaluationConfig = field(default_factory=EvaluationConfig)
    duplicates: DuplicatesConfig = field(default_factory=DuplicatesConfig)
    reporting: ReportingConfig = field(default_factory=ReportingConfig)

    def resolve_path(self, path_str: str, base_dir: Path | None = None) -> Path:
        p = Path(path_str)
        if p.is_absolute():
            return p
        root = base_dir if base_dir is not None else Path.cwd()
        return (root / p).resolve()


def _merge_dataclass(cls: type, data: dict[str, Any] | None):
    if not data:
        return cls()
    valid_fields = set(cls.__dataclass_fields__.keys())
    unknown = set(data.keys()) - valid_fields
    if unknown:
        raise ValueError(f"Unknown config key(s) for {cls.__name__}: {sorted(unknown)}")
    return cls(**data)


def load_config(config_path: str | Path | None = None) -> PipelineConfig:
    """Load pipeline configuration from YAML, falling back to defaults."""
    if config_path is None:
        return PipelineConfig()
    path = Path(config_path)
    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {path}")
    with path.open("r", encoding="utf-8") as f:
        raw = yaml.safe_load(f) or {}
    if not isinstance(raw, dict):
        raise ValueError(f"Configuration root must be a mapping, got {type(raw).__name__}")

    section_map = {
        "paths": PathsConfig,
        "ingestion": IngestionConfig,
        "conversion": ConversionConfig,
        "quality": QualityConfig,
        "asr": ASRConfig,
        "diarization": DiarizationConfig,
        "evaluation": EvaluationConfig,
        "duplicates": DuplicatesConfig,
        "reporting": ReportingConfig,
    }
    unknown_sections = set(raw.keys()) - set(section_map.keys())
    if unknown_sections:
        raise ValueError(f"Unknown top-level config section(s): {sorted(unknown_sections)}")

    kwargs = {name: _merge_dataclass(cls, raw.get(name)) for name, cls in section_map.items()}
    return PipelineConfig(**kwargs)
