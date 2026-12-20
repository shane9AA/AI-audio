# Audio Intelligence & Validation Pipeline

Automated, modular, local-only pipeline for preparing, validating, transcribing, diarizing, evaluating, deduplicating, and reporting on multilingual, multi-speaker conversational audio datasets (target: 2-hour dataset).

> [!IMPORTANT]
> **Missing Repository Inputs at Setup Time:** Both `z:\AI-audio` and the remote repository `https://github.com/shane9AA/AI-audio.git` were empty when this pipeline was built. **`AGENTS.md` and Muse's licensing research files were not found.**
> Accordingly, every recording defaults to `license: "unknown"` and `commercial_rights_verified: false` until verified against Muse's licensing research. See [docs/LICENSING_STATUS.md](docs/LICENSING_STATUS.md).

## Directory Layout

```text
AI-audio/
├── audio/
│   ├── raw/                  # Immutable original recordings (never modified)
│   └── processed/            # Standardized FFmpeg-converted WAV copies
├── transcripts/
│   ├── generated/            # Local ASR outputs (JSON, SRT, TXT)
│   ├── diarized/             # Speaker diarization outputs (JSON, RTTM)
│   └── reference/            # Optional ground-truth reference annotations
├── pipeline/                 # Independent, configurable Python modules
│   ├── config.py             # YAML configuration dataclasses & validator
│   ├── models.py             # Shared data models
│   ├── ffmpeg_utils.py       # ffmpeg / ffprobe / fpcalc discovery
│   ├── ingestion.py          # Module 1: Ingestion, SHA-256, metadata, provenance
│   ├── quality.py            # Module 2: Sample rate, bit depth, channels, codec, duration, clipping, noise/SNR, silence
│   ├── conversion.py         # Module 3: FFmpeg conversion preserving originals
│   ├── asr.py                # Module 4: Local multilingual faster-whisper transcription
│   ├── diarization.py        # Module 5: Local pyannote.audio speaker diarization, transitions, overlap detection
│   ├── evaluation.py         # Module 6: WER/CER, speaker attribution (DER proxy), timestamp MAE/RMSE
│   ├── duplicates.py         # Module 7: SHA-256 exact match + spectral-peak fingerprint + MFCC cosine similarity
│   ├── reporting.py          # Module 8: JSON & CSV dataset reports
│   └── cli.py                # End-to-end & per-module CLI runner
├── metadata/
│   ├── provenance.template.json
│   └── manifest.json         # Generated on ingest
├── reports/                  # Generated JSON and CSV reports
├── config/
│   └── default.yaml          # Tunable thresholds, paths, and backend options
├── docs/
│   └── LICENSING_STATUS.md   # Pending Muse research checklist
└── tests/
    └── test_pipeline.py      # Unit & integration tests
```

## Setup

Python **3.10–3.12** is recommended for compatibility with audio/ML libraries (this environment uses Python 3.12).

### 1. Core Dependencies (Ingestion, Quality, FFmpeg Conversion, Evaluation, Duplicates, Reporting)

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

FFmpeg notes:
- If `ffmpeg` and `ffprobe` are installed on `PATH`, the pipeline uses them automatically.
- Otherwise, `imageio-ffmpeg` (included in `requirements.txt`) provides a bundled `ffmpeg` binary for conversion, and metadata extraction falls back cleanly to `soundfile` + `mutagen`.

### 2. Optional Heavy ML Dependencies (Local ASR & Speaker Diarization)

```powershell
pip install -r requirements-ml.txt
```

- **ASR (`faster-whisper`)**: Runs locally (CPU `int8` or CUDA). No audio leaves the machine.
- **Diarization (`pyannote.audio`)**: Requires either a local model path (`diarization.local_model_path` in `config/default.yaml`) or a user-supplied `HF_TOKEN` environment variable after accepting Hugging Face model terms. Never commit tokens to Git.
- If optional ML packages or `HF_TOKEN` are missing, the pipeline **never fabricates** transcripts or speaker labels; it records explicit `missing_dependency` or `auth_required` statuses in the final reports.

## Usage

All modules are independent and configurable via `config/default.yaml`.

### Full End-to-End Run

```powershell
.\.venv\Scripts\python.exe -m pipeline.cli --config config/default.yaml run --input audio/raw
```

Optional flags to skip heavy ML stages when verifying ingestion/quality/duplicates only:

```powershell
.\.venv\Scripts\python.exe -m pipeline.cli run --input path/to/source_audio --skip-asr --skip-diarize
```

### Individual Modules

```powershell
.\.venv\Scripts\python.exe -m pipeline.cli ingest --input path/to/source_audio
.\.venv\Scripts\python.exe -m pipeline.cli validate --output reports/quality.json
.\.venv\Scripts\python.exe -m pipeline.cli convert --output reports/conversion.json
.\.venv\Scripts\python.exe -m pipeline.cli transcribe --model-size base --device auto
.\.venv\Scripts\python.exe -m pipeline.cli diarize --device auto
.\.venv\Scripts\python.exe -m pipeline.cli evaluate --output reports/evaluation.json
.\.venv\Scripts\python.exe -m pipeline.cli dedupe --output reports/duplicates.json
```

### Generated Reports

After running the pipeline, inspect `reports/`:
- `pipeline_report.json` — Complete summary, disclaimers, duplicate clusters, provenance/licensing breakdown, and per-file details.
- `pipeline_report.csv` — Flat tabular summary (accepted / needs_review / rejected / technical_failure, quality metrics, ASR/diarization statuses, WER/CER, speaker attribution, license flags, missing annotations).
- `duplicates_report.csv` — Pairwise exact SHA-256 and near-duplicate fingerprint/embedding matches.
- `technical_failures.csv` — Filtered log of errors, missing dependencies, and auth-required stages.

## Verification

Run the automated test suite:

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

Latest verified result (Python 3.12.4, Windows, bundled `imageio-ffmpeg` binary):
- `10 passed` covering config validation, WAV/FLAC/MP3 ingestion & original preservation, FFmpeg conversion (44.1 kHz stereo 24-bit → 16 kHz mono 16-bit), quality gating (clean, clipped, silent, noisy, low sample rate, short duration), ASR (mock happy path + missing dependency safety), diarization (transitions, overlaps, RTTM export, missing dependency/auth safety), WER/CER + optimal speaker mapping + timestamp accuracy + missing references, exact SHA-256 + near-duplicate fingerprinting, and end-to-end JSON/CSV reporting.

## Constraints & Integrity Policy

- **No fabricated outputs**: Missing transcripts, speaker labels, metadata, and reference annotations are explicitly flagged.
- **No originality claims**: Audio fingerprinting, SHA-256 checks, and model recognition never prove training-data originality or authorship.
- **Original preservation**: Source files are hashed via SHA-256 and never overwritten; converted copies always go to `audio/processed/`.
- **Provenance & licensing**: Copy `metadata/provenance.template.json` to `metadata/provenance.json` and fill in verified entries once Muse's licensing research is available. Set `ingestion.require_verified_license_for_accept: true` in `config/default.yaml` to enforce hard gating on verified commercial rights.
- **Privacy & local execution**: No recordings are uploaded to third-party APIs.
