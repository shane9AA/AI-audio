"""Comprehensive unit and integration tests for the Audio Intelligence & Validation Pipeline."""

from __future__ import annotations

import csv
import json
import subprocess
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
import soundfile as sf

from pipeline.asr import transcribe_audio
from pipeline.cli import run_pipeline
from pipeline.config import (
    ASRConfig,
    ConversionConfig,
    DiarizationConfig,
    DuplicatesConfig,
    EvaluationConfig,
    IngestionConfig,
    PipelineConfig,
    QualityConfig,
    load_config,
)
from pipeline.conversion import convert_audio_file
from pipeline.diarization import (
    detect_overlapping_speech,
    detect_speaker_transitions,
    diarize_audio,
)
from pipeline.duplicates import compute_audio_fingerprint, detect_duplicates
from pipeline.evaluation import (
    compute_wer_and_cer,
    evaluate_recording,
    evaluate_speaker_attribution,
    evaluate_timestamps,
)
from pipeline.ffmpeg_utils import find_ffmpeg
from pipeline.ingestion import compute_sha256, ingest_dataset, ingest_file
from pipeline.models import ASRResult, DiarizationResult, SpeakerSegment, TranscriptSegment
from pipeline.quality import validate_audio_quality


def _make_speech_like_signal(sr: int = 16000, duration_sec: float = 2.0, freq: float = 220.0, amp: float = 0.35) -> np.ndarray:
    """Create a deterministic modulated multi-harmonic wave with short pauses."""
    t = np.linspace(0, duration_sec, int(sr * duration_sec), endpoint=False)
    carrier = (
        0.6 * np.sin(2 * np.pi * freq * t)
        + 0.3 * np.sin(2 * np.pi * (2.0 * freq) * t)
        + 0.1 * np.sin(2 * np.pi * (3.0 * freq) * t)
    )
    # Amplitude envelope simulating spoken syllables and pauses
    env = 0.5 + 0.5 * np.sin(2 * np.pi * 2.5 * t)
    env = np.where(env > 0.25, env, 0.002)
    return (amp * carrier * env).astype(np.float32)


def _write_wav(path: Path, data: np.ndarray, sr: int = 16000, subtype: str = "PCM_16") -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(path), data, sr, subtype=subtype)
    return path


def _make_mp3_via_ffmpeg(wav_path: Path, mp3_path: Path) -> bool:
    ffmpeg = find_ffmpeg()
    if not ffmpeg:
        return False
    proc = subprocess.run(
        [ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-i", str(wav_path), "-b:a", "128k", str(mp3_path)],
        capture_output=True,
        text=True,
        check=False,
    )
    return proc.returncode == 0 and mp3_path.exists()


@pytest.fixture
def sample_dir(tmp_path: Path) -> Path:
    d = tmp_path / "src_audio"
    d.mkdir(parents=True, exist_ok=True)
    sig = _make_speech_like_signal(sr=16000, duration_sec=2.0, freq=220.0, amp=0.4)
    _write_wav(d / "clean.wav", sig, sr=16000, subtype="PCM_16")
    sf.write(str(d / "clean.flac"), sig, 16000, format="FLAC", subtype="PCM_16")
    return d


def test_config_loads_default_yaml():
    cfg_path = Path(__file__).resolve().parent.parent / "config" / "default.yaml"
    cfg = load_config(cfg_path)
    assert cfg.conversion.preserve_originals is True
    assert cfg.quality.min_sample_rate_hz == 16000
    assert cfg.reporting.dataset_target_hours == 2.0


def test_config_rejects_unknown_keys(tmp_path: Path):
    bad = tmp_path / "bad.yaml"
    bad.write_text("quality:\n  nonexistent_key: 123\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Unknown config key"):
        load_config(bad)


def test_ingestion_wav_flac_mp3_and_original_preservation(sample_dir: Path, tmp_path: Path):
    mp3_path = sample_dir / "clean.mp3"
    has_mp3 = _make_mp3_via_ffmpeg(sample_dir / "clean.wav", mp3_path)

    raw_dir = tmp_path / "raw_copy"
    cfg = IngestionConfig(copy_to_raw=True, set_readonly_on_copy=True)
    orig_wav = sample_dir / "clean.wav"
    orig_hash = compute_sha256(orig_wav)

    meta_wav = ingest_file(orig_wav, cfg, raw_audio_dir=raw_dir, root_dir=sample_dir)
    assert meta_wav.error is None
    assert meta_wav.sha256 == orig_hash
    assert meta_wav.sample_rate_hz == 16000
    assert meta_wav.bit_depth == 16
    assert meta_wav.channels == 1
    assert meta_wav.codec == "pcm_s16le"
    assert abs(meta_wav.duration_sec - 2.0) < 0.05
    assert Path(meta_wav.preserved_path).exists()
    assert meta_wav.provenance.commercial_rights_verified is False
    assert meta_wav.provenance.license == "unknown"

    meta_flac = ingest_file(sample_dir / "clean.flac", cfg, raw_audio_dir=raw_dir, root_dir=sample_dir)
    assert meta_flac.codec == "flac"
    assert meta_flac.bit_depth == 16
    assert meta_flac.error is None

    if has_mp3:
        meta_mp3 = ingest_file(mp3_path, cfg, raw_audio_dir=raw_dir, root_dir=sample_dir)
        assert meta_mp3.error is None
        assert meta_mp3.codec == "mp3"
        assert meta_mp3.sample_rate_hz == 16000
        assert meta_mp3.duration_sec is not None and meta_mp3.duration_sec > 1.8


def test_conversion_preserves_original_and_standardizes_format(tmp_path: Path):
    if not find_ffmpeg():
        pytest.skip("FFmpeg unavailable in test environment.")

    stereo_44k = np.column_stack(
        [
            _make_speech_like_signal(sr=44100, duration_sec=1.5, freq=260.0),
            _make_speech_like_signal(sr=44100, duration_sec=1.5, freq=300.0),
        ]
    )
    src = _write_wav(tmp_path / "stereo_44k.wav", stereo_44k, sr=44100, subtype="PCM_24")
    before_hash = compute_sha256(src)

    meta = ingest_file(src, IngestionConfig(copy_to_raw=False))
    conv_dir = tmp_path / "processed"
    conv_cfg = ConversionConfig(enabled=True, target_sample_rate=16000, target_channels=1, target_codec="pcm_s16le")
    res = convert_audio_file(meta, conv_dir, conv_cfg)

    assert res.status == "converted"
    assert res.output_path is not None
    out_path = Path(res.output_path)
    assert out_path.exists()
    assert out_path.resolve() != src.resolve()
    assert compute_sha256(src) == before_hash

    info = sf.info(str(out_path))
    assert info.samplerate == 16000
    assert info.channels == 1
    assert info.subtype == "PCM_16"

    # Second run skips idempotently
    res2 = convert_audio_file(meta, conv_dir, conv_cfg)
    assert res2.status == "skipped_exists"


def test_quality_validation_categories(tmp_path: Path):
    q_cfg = QualityConfig()
    ing_cfg = IngestionConfig()

    # 1. Clean speech-like recording -> accepted
    clean = _write_wav(tmp_path / "clean.wav", _make_speech_like_signal(16000, 2.0, amp=0.35), 16000)
    q_clean = validate_audio_quality(ingest_file(clean, ing_cfg), q_cfg)
    assert q_clean.status == "accepted", q_clean.issues
    assert q_clean.metrics.clipping_ratio == 0.0
    assert q_clean.metrics.snr_db is not None and q_clean.metrics.snr_db > 15.0

    # 2. Clipped recording -> rejected
    clipped_sig = np.clip(_make_speech_like_signal(16000, 2.0, amp=3.0), -1.0, 1.0)
    clipped = _write_wav(tmp_path / "clipped.wav", clipped_sig, 16000)
    q_clip = validate_audio_quality(ingest_file(clipped, ing_cfg), q_cfg)
    assert q_clip.status == "rejected"
    assert any(c.name == "clipping" and c.status == "fail" for c in q_clip.checks)

    # 3. Pure silence -> rejected
    silence = _write_wav(tmp_path / "silent.wav", np.zeros(16000 * 2, dtype=np.float32), 16000)
    q_sil = validate_audio_quality(ingest_file(silence, ing_cfg), q_cfg)
    assert q_sil.status == "rejected"
    assert any(c.name == "silence" and c.status == "fail" for c in q_sil.checks)
    assert q_sil.metrics.silence_ratio == 1.0

    # 4. Constant loud white noise (low SNR) -> rejected
    rng = np.random.default_rng(42)
    noisy_sig = (0.2 * rng.standard_normal(16000 * 2)).astype(np.float32)
    noisy = _write_wav(tmp_path / "noisy.wav", noisy_sig, 16000)
    q_noisy = validate_audio_quality(ingest_file(noisy, ing_cfg), q_cfg)
    assert q_noisy.status == "rejected"
    assert any(c.name == "snr_noise" and c.status == "fail" for c in q_noisy.checks)

    # 5. Low sample rate & too short -> rejected
    low_sr = _write_wav(tmp_path / "low_sr.wav", _make_speech_like_signal(8000, 0.5), 8000)
    q_low = validate_audio_quality(ingest_file(low_sr, ing_cfg), q_cfg)
    assert q_low.status == "rejected"
    failed_names = {c.name for c in q_low.checks if c.status == "fail"}
    assert {"sample_rate", "duration"}.issubset(failed_names)


def test_asr_with_mock_model_and_missing_dependency_safety(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    wav = _write_wav(tmp_path / "speech.wav", _make_speech_like_signal(16000, 1.5), 16000)

    class FakeModel:
        def transcribe(self, audio_path, **kwargs):
            segs = [
                SimpleNamespace(
                    start=0.0,
                    end=1.1,
                    text=" Hello world ",
                    avg_logprob=-0.2,
                    no_speech_prob=0.05,
                    words=[
                        SimpleNamespace(word=" Hello", start=0.0, end=0.5, probability=0.98),
                        SimpleNamespace(word=" world", start=0.55, end=1.1, probability=0.97),
                    ],
                )
            ]
            info = SimpleNamespace(language="en", language_probability=0.99)
            return iter(segs), info

    res = transcribe_audio("speech.wav", wav, tmp_path / "gen", ASRConfig(), model=FakeModel())
    assert res.status == "completed"
    assert res.detected_language == "en"
    assert res.full_text == "Hello world"
    assert len(res.segments) == 1
    assert len(res.segments[0].words) == 2
    assert Path(res.output_json).exists()
    assert Path(res.output_srt).exists()
    assert Path(res.output_txt).exists()

    # Missing faster-whisper must never fabricate transcript
    import pipeline.asr as asr_mod

    def raise_import(cfg):
        raise ImportError("no faster_whisper")

    monkeypatch.setattr(asr_mod, "_load_whisper_model", raise_import)
    res_missing = transcribe_audio("speech.wav", wav, tmp_path / "gen2", ASRConfig())
    assert res_missing.status == "missing_dependency"
    assert res_missing.full_text is None
    assert res_missing.segments == []


def test_diarization_transitions_overlaps_and_no_fabrication(tmp_path: Path):
    segs = [
        SpeakerSegment("SPEAKER_00", 0.0, 2.0, 2.0),
        SpeakerSegment("SPEAKER_01", 1.5, 3.5, 2.0),
        SpeakerSegment("SPEAKER_00", 4.0, 5.0, 1.0),
    ]
    transitions = detect_speaker_transitions(segs)
    assert len(transitions) == 2
    assert transitions[0].from_speaker == "SPEAKER_00"
    assert transitions[0].to_speaker == "SPEAKER_01"
    assert transitions[0].gap_sec == pytest.approx(-0.5)
    assert transitions[1].gap_sec == pytest.approx(0.5)

    overlaps = detect_overlapping_speech(segs, min_duration_sec=0.05)
    assert len(overlaps) == 1
    assert overlaps[0].start_sec == pytest.approx(1.5)
    assert overlaps[0].end_sec == pytest.approx(2.0)
    assert overlaps[0].speakers == ["SPEAKER_00", "SPEAKER_01"]

    wav = _write_wav(tmp_path / "dialog.wav", _make_speech_like_signal(16000, 1.5), 16000)

    class FakeTurn:
        def __init__(self, start: float, end: float):
            self.start = start
            self.end = end

    class FakeAnnotation:
        def itertracks(self, yield_label: bool = True):
            yield FakeTurn(0.0, 0.8), None, "SPEAKER_00"
            yield FakeTurn(0.6, 1.4), None, "SPEAKER_01"

    res = diarize_audio("dialog.wav", wav, tmp_path / "diar", DiarizationConfig(), pipeline_obj=lambda p, **kw: FakeAnnotation())
    assert res.status == "completed"
    assert res.num_speakers == 2
    assert res.overlap_duration_sec == pytest.approx(0.2)
    assert Path(res.output_rttm).exists()

    # Without pyannote/HF_TOKEN, speaker labels must NEVER be fabricated
    res_unavail = diarize_audio("dialog.wav", wav, tmp_path / "diar2", DiarizationConfig(hf_token_env="MISSING_HF_TOKEN_TEST"))
    assert res_unavail.status in {"missing_dependency", "auth_required"}
    assert res_unavail.speaker_ids == []
    assert res_unavail.segments == []


def test_evaluation_wer_speaker_mapping_timestamps_and_missing_ref(tmp_path: Path):
    cfg = EvaluationConfig()
    m = compute_wer_and_cer("Hello, world! This is a test.", "hello world this was a test", cfg)
    assert m["wer"] == pytest.approx(1 / 6, abs=0.001)
    assert m["substitutions"] == 1
    assert m["deletions"] == 0
    assert m["insertions"] == 0

    # Ensure Devanagari matras/combining marks are preserved (not shredded into fragments)
    m_hi = compute_wer_and_cer("खेती-बाड़ी करनी है।", "खेती बाड़ी करनी है", cfg)
    assert m_hi["wer"] == 0.0
    assert m_hi["reference_word_count"] == 4

    # Permutation-invariant speaker mapping: A->SPEAKER_1, B->SPEAKER_0
    ref_spk = [SpeakerSegment("A", 0.0, 2.0, 2.0), SpeakerSegment("B", 2.0, 4.0, 2.0)]
    hyp_spk = [SpeakerSegment("SPEAKER_1", 0.0, 2.0, 2.0), SpeakerSegment("SPEAKER_0", 2.0, 4.0, 2.0)]
    spk_eval = evaluate_speaker_attribution(ref_spk, hyp_spk, frame_ms=100.0)
    assert spk_eval["speaker_attribution_accuracy"] == 1.0
    assert spk_eval["diarization_error_rate_proxy"] == 0.0
    assert spk_eval["speaker_mapping"] == {"SPEAKER_1": "A", "SPEAKER_0": "B"}

    ts_eval = evaluate_timestamps(
        [TranscriptSegment(0, 0.0, 2.0, "hi"), TranscriptSegment(1, 2.0, 4.0, "bye")],
        [TranscriptSegment(0, 0.1, 1.9, "hi"), TranscriptSegment(1, 2.1, 4.1, "bye")],
    )
    assert ts_eval["timestamp_mae_sec"] == pytest.approx(0.1)
    assert ts_eval["compared_segments"] == 2

    # Missing reference reporting
    res_missing = evaluate_recording("missing.wav", tmp_path / "refs", None, None, cfg)
    assert res_missing.status == "missing_reference"
    assert "reference_transcript" in res_missing.missing_annotations

    # Full evaluation against JSON reference
    ref_dir = tmp_path / "refs"
    ref_dir.mkdir()
    (ref_dir / "clip1.json").write_text(
        json.dumps(
            {
                "segments": [
                    {"start_sec": 0.0, "end_sec": 2.0, "speaker_id": "S1", "text": "good morning"},
                    {"start_sec": 2.0, "end_sec": 4.0, "speaker_id": "S2", "text": "hello there"},
                ]
            }
        ),
        encoding="utf-8",
    )
    asr = ASRResult(
        file_id="clip1.wav",
        status="completed",
        audio_path="clip1.wav",
        backend="mock",
        model_size="base",
        full_text="good morning hello there",
        segments=[
            TranscriptSegment(0, 0.0, 2.0, "good morning"),
            TranscriptSegment(1, 2.0, 4.0, "hello there"),
        ],
    )
    diar = DiarizationResult(
        file_id="clip1.wav",
        status="completed",
        audio_path="clip1.wav",
        backend="mock",
        model_name="mock",
        num_speakers=2,
        speaker_ids=["SPEAKER_00", "SPEAKER_01"],
        segments=[
            SpeakerSegment("SPEAKER_00", 0.0, 2.0, 2.0),
            SpeakerSegment("SPEAKER_01", 2.0, 4.0, 2.0),
        ],
    )
    ev = evaluate_recording("clip1.wav", ref_dir, asr, diar, cfg)
    assert ev.status == "completed"
    assert ev.wer == 0.0
    assert ev.speaker_attribution_accuracy == 1.0
    assert ev.timestamp_mae_sec == 0.0


def test_duplicate_detection_exact_and_near(tmp_path: Path):
    base = _make_speech_like_signal(16000, 2.5, freq=220.0, amp=0.4)
    p1 = _write_wav(tmp_path / "orig.wav", base, 16000)
    p2 = tmp_path / "exact_copy.wav"
    p2.write_bytes(p1.read_bytes())

    # Near duplicate: slightly attenuated + tiny noise so SHA-256 differs
    rng = np.random.default_rng(7)
    near_sig = (base * 0.92 + 0.002 * rng.standard_normal(base.size)).astype(np.float32)
    p3 = _write_wav(tmp_path / "near_copy.wav", near_sig, 16000)

    # Distinct recording with different pitch/modulation
    t = np.linspace(0, 2.5, int(16000 * 2.5), endpoint=False)
    diff_sig = (0.35 * np.sin(2 * np.pi * 660.0 * t) * (0.5 + 0.5 * np.sin(2 * np.pi * 7.0 * t))).astype(np.float32)
    p4 = _write_wav(tmp_path / "different.wav", diff_sig, 16000)

    ing_cfg = IngestionConfig()
    recs = [ingest_file(p, ing_cfg, root_dir=tmp_path) for p in (p1, p2, p3, p4)]
    dup_report = detect_duplicates(recs, DuplicatesConfig())

    assert dup_report.status == "completed"
    assert dup_report.exact_groups == [["exact_copy.wav", "orig.wav"]]
    types_by_pair = {(m.file_id_a, m.file_id_b): m.duplicate_type for m in dup_report.matches}
    assert types_by_pair.get(("exact_copy.wav", "orig.wav")) == "exact_sha256"
    assert ("near_copy.wav", "orig.wav") in types_by_pair
    assert "originality" in dup_report.disclaimer.lower()

    # Ensure different.wav is not grouped with orig.wav
    assert not any("different.wav" in g for g in dup_report.exact_groups)
    fp1, emb1, dur1 = compute_audio_fingerprint(p1, DuplicatesConfig())
    assert len(fp1) > 0 and emb1.shape == (40,) and dur1 == pytest.approx(2.5, abs=0.05)


def test_end_to_end_pipeline_and_reports(tmp_path: Path):
    src_dir = tmp_path / "dataset"
    clean = _make_speech_like_signal(16000, 2.0, freq=220.0, amp=0.35)
    p_clean = _write_wav(src_dir / "sample_clean.wav", clean, 16000)
    (src_dir / "sample_dup.wav").write_bytes(p_clean.read_bytes())
    _write_wav(src_dir / "sample_clipped.wav", np.clip(clean * 5.0, -1.0, 1.0), 16000)

    cfg = PipelineConfig()
    cfg.ingestion.copy_to_raw = True
    cfg.asr.enabled = False
    cfg.diarization.enabled = False

    out = run_pipeline(cfg, input_dir=src_dir, base_dir=tmp_path, run_asr=False, run_diarization=False)
    summary = out["summary"]
    assert summary["total_recordings"] == 3
    assert summary["exact_duplicate_groups"] == 1
    assert summary["commercial_rights_unverified_count"] == 3
    assert summary["files_with_missing_annotations"] == 3

    json_path = Path(out["reports"]["json"])
    csv_path = Path(out["reports"]["csv"])
    dup_csv_path = Path(out["reports"]["duplicates_csv"])
    fail_csv_path = Path(out["reports"]["failures_csv"])

    for p in (json_path, csv_path, dup_csv_path, fail_csv_path):
        assert p.exists()

    payload = json.loads(json_path.read_text(encoding="utf-8"))
    assert len(payload["records"]) == 3
    assert any("originality" in d.lower() for d in payload["disclaimers"])
    assert any("muse" in d.lower() for d in payload["disclaimers"])

    with csv_path.open("r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 3
    by_name = {r["file_name"]: r for r in rows}
    assert by_name["sample_clipped.wav"]["overall_status"] == "rejected"
    assert by_name["sample_clipped.wav"]["technical_status"] == "ineligible"
    assert by_name["sample_dup.wav"]["overall_status"] == "rejected"
    assert by_name["sample_clean.wav"]["technical_status"] == "eligible"
    assert by_name["sample_clean.wav"]["commercial_licensing_status"] == "unverified"
    assert by_name["sample_clean.wav"]["commercial_rights_verified"] == "False"
    assert summary["meets_target_duration_technical"] is False
    assert summary["meets_target_duration_commercial"] is False
