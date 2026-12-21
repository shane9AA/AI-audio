# Audio Intelligence — Conversational Audio Sample & Validation Pipeline

Automated ingestion, audio quality validation, ASR benchmarking, diarization evaluation, duplicate detection, and provenance tracking for a 2-hour multilingual, multi-speaker conversational audio sample.

## Licensing Status

> **Technical validation passed. No recording is approved for commercial AI training or redistribution. Rights and consent evidence are being closed in Phase 4 commercial acquisition; see `research/licensing_research.md` and `metadata/acquisition_manifest.csv`.**

## Sample Summary

| Metric | Value | Source |
|---|---|---|
| Total recordings | **17** | `metadata/acquisition_manifest.csv` |
| Combined duration | **121.85 min** (`7,310.75 s` / `2.0308 h`) | `reports/pipeline_report.json` |
| Hindi (code-mixed, Indic DiarBench) | **7 recordings, 60.03 min** (`3,601.99 s`), 2–3 speakers/rec | `audio/raw/indic-diarbench-hindi/` |
| English (NOTSOFAR-1 train set) | **10 recordings, 61.81 min** (`3,708.76 s`), 4 speakers (shared group) | `audio/raw/notsofar-1/` |
| Audio format | Native **16 kHz**, 16-bit, mono `pcm_s16le` WAV (not native 48 kHz) | `reports/pipeline_report.csv` |
| SHA-256 verification | **17 / 17** match `metadata/acquisition_manifest.csv` | `reports/PHASE3_REPORT.md` |
| Duplicates (exact / near) | **0 exact / 0 near** (136 pairs checked) | `reports/duplicates_report.csv` |
| Ground-truth overlap | Hindi **17.5%** (656 intervals, 720.95 s); English **15.4%** (1,253 intervals, 642.90 s) | `reports/PHASE3_REPORT.md` |

## Folder Map

| Path | Contents |
|---|---|
| `audio/raw/` | Immutable source WAVs (`indic-diarbench-hindi/`, `notsofar-1/`) and `audio/README.md` |
| `audio/processed/` | Local FFmpeg-standardized copies (gitignored) |
| `metadata/` | `acquisition_manifest.csv`, `manifest.json`, `provenance.json`, `provenance.template.json`, and original `transcripts/` (`indic-diarbench-hindi/`, `notsofar-1/` incl. `LICENSE-CC-BY-4.0.txt`) |
| `transcripts/reference/` | Normalized reference JSONs (17 files) used by `pipeline/evaluation.py` |
| `transcripts/generated/` | Baseline Phase 3 `faster-whisper` transcripts (JSON, SRT, TXT) |
| `transcripts/diarized/` | Placeholder for automated diarization outputs (currently empty; pending `HF_TOKEN`) |
| `research/` | `dataset_sources.csv` (29 sources), `licensing_research.md`, `source_comparison.md` |
| `pipeline/` | Configurable Python modules (`ingestion`, `quality`, `conversion`, `asr`, `diarization`, `evaluation`, `duplicates`, `reporting`, `cli`) |
| `scripts/` | Phase 4 runners: `run_phase4.py` (GPU ASR benchmark) and `eval_diarization.py` (overlap-aware DER) |
| `reports/` | Phase 3 (`PHASE3_REPORT.md`, `pipeline_report.{json,csv}`, `duplicates_report.csv`, `technical_failures.csv`) and Phase 4 (`phase4/`) |
| `config/` | `default.yaml` pipeline thresholds and paths |
| `docs/` | `LICENSING_STATUS.md`, `PYANNOTE_SETUP.md` |
| `tests/` | `test_pipeline.py` (10 unit/integration tests) |
| `agent.md` | Shared project rules for Research and Engineering agents |

## Headline Results

All numbers below are traceable to `reports/PHASE3_REPORT.md`, `reports/phase4/PHASE4_COMPARISON_REPORT.md`, `reports/phase4/baseline_rescored.json`, and `reports/phase4/experiments.json`. Hindi WER/CER values use the fixed Unicode Devanagari normalizer (`pipeline/evaluation.py`, commit `c74e3b0`).

### Audio Quality & Integrity (Phase 3)
- **Technical eligibility:** `17 / 17` `eligible` (0 integrity errors, 0 rejected on audio quality).
- **SNR contrast:** Hindi near-field (`hindi_079`–`081`) **44.4–64.2 dB** vs. far-field (`hindi_058`–`063`) **11.7–20.1 dB**; NOTSOFAR-1 English **21.6–31.2 dB**.

### ASR Benchmark — Hindi (`faster-whisper`, CUDA `int8_float16`, GTX 1650 Ti 4 GB)

| Recording | P3 Baseline (`small`, `vad=True`, gates on) | `large-v3-turbo` (gates off) | `large-v3` Full (gates off) |
|---|---:|---:|---:|
| `hindi_062_hindi_ff_012` (far-field) | WER **94.21%** (cov 31.3%, del 79.2%) | WER **84.15%** (`RTF=0.363`, cov 94.5%) | WER **78.10%** (`RTF=1.620`, CER 67.82%, cov 85.5%) |
| `hindi_063_hindi_ff_013` (far-field) | WER **89.67%** (cov 42.9%, del 71.7%) | WER **61.43%** (`RTF=0.295`, cov 92.4%) | WER **53.93%** (`RTF=1.530`, CER 44.09%, cov 97.5%) |
| `hindi_079_hindi_nf_008` (near-field) | — | WER **63.99%** (`RTF=0.183`, CER 44.91%) | WER **65.13%** (`RTF=0.754`, CER 47.62%, cov 99.3%) |

- **Root cause of Phase 3 Hindi drops:** Silero VAD kept `100.0%` of both `hindi_062` and `hindi_063`. Whisper's internal 30-second window gates (`no_speech_threshold=0.6`, `log_prob_threshold=-1.0`, `condition_on_previous_text=True`) caused the 30/60/90 s gaps. Disabling them increased far-field `small` coverage from `10.1%–42.9%` to `78.9%–90.3%`.
- **English anchor (`MTG_30830_sc_meetup_0_ch0.wav`, `faster-whisper base`, CPU `int8`):** WER **14.48%**, CER **8.74%**, deletion rate **5.0%**, timestamp MAE **1.302 s** (`reports/PHASE3_REPORT.md`).

### Speaker Diarization
- **Automated diarization:** **`0 / 17` completed** (`missing_dependency` / `pending HF_TOKEN`). No speaker labels were fabricated. See `reports/phase4/diarization_eval.json` and `docs/PYANNOTE_SETUP.md`.

## Setup & Usage

Python 3.10–3.12 recommended.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
# Optional ML packages (faster-whisper, pyannote.audio, torch):
pip install -r requirements-ml.txt
```

### Run Validation & Full Pipeline

```powershell
# Unit & integration tests
.\.venv\Scripts\python.exe -m pytest -v

# Full validation, conversion, duplicate check, and reporting (skip heavy ML)
.\.venv\Scripts\python.exe -m pipeline.cli --config config/default.yaml run --input audio/raw --skip-asr --skip-diarize

# Individual modules
.\.venv\Scripts\python.exe -m pipeline.cli ingest --input audio/raw
.\.venv\Scripts\python.exe -m pipeline.cli validate
.\.venv\Scripts\python.exe -m pipeline.cli convert
.\.venv\Scripts\python.exe -m pipeline.cli dedupe
```

### Run Phase 4 ASR Benchmark

```powershell
.\.venv\Scripts\python.exe scripts/run_phase4.py `
  --name large_v3_turbo_no_gates `
  --model deepdml/faster-whisper-large-v3-turbo-ct2 `
  --device cuda --compute-type int8_float16 --language hi `
  --no-speech-threshold none --log-prob-threshold none --no-condition-prev `
  --beam-size 3
```

### Run Diarization & Overlap-Aware DER Evaluation

Requires accepting Hugging Face model terms and setting `$env:HF_TOKEN` (full steps in `docs/PYANNOTE_SETUP.md`):

```powershell
.\.venv\Scripts\python.exe -m pipeline.cli --config config/default.yaml diarize --device auto
.\.venv\Scripts\python.exe scripts/eval_diarization.py
```

## Branch Guide

| Branch | Purpose |
|---|---|
| `main` | Shared project rules (`agent.md`) — untouched during consolidation |
| `research/dataset-sources` | Dataset and licensing research (`research/`) |
| `acquisition/initial-2h-sample` | Acquired 17-recording audio sample, original transcripts, and manifest |
| `feat/audio-validation-pipeline` | **Consolidated branch** merging `acquisition/initial-2h-sample` with the pipeline, scripts, tests, Phase 3 & Phase 4 reports, and this README |

## Notes & Constraints
- No missing transcripts, speaker labels, metadata, or licensing approvals are fabricated.
- Audio hashes, fingerprints, and ASR recognition do not prove training-data originality or authorship.
- All processing runs locally; no recordings are uploaded to third-party APIs.
