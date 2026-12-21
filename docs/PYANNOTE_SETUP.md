# Speaker Diarization Setup (`pyannote.audio`) & Authentication Guide

## Current Status
- `pyannote.audio` (`3.4.0`) + `pyannote.metrics` (`3.2.1`) dependency graph resolved cleanly on Python 3.12 (no conflicts with `numpy 2.5.5`, `librosa`, or `faster-whisper`).
- **`HF_TOKEN` is NOT currently set in this environment.**
- Because `pyannote/speaker-diarization-3.1` and its sub-models are **gated** on Hugging Face, automated diarization **cannot** run until you accept the model license terms and supply your own `HF_TOKEN`. No speaker labels are fabricated while `HF_TOKEN` is missing.

## Step-by-Step Setup

### 1. Install `pyannote.audio` in the project venv

```powershell
.\.venv\Scripts\python.exe -m pip install "pyannote.audio>=3.1,<4.0"
```

### 2. Accept Hugging Face Gated Model Licenses
Log in to Hugging Face and accept the user conditions on **all** required model cards:
1. https://huggingface.co/pyannote/speaker-diarization-3.1
2. https://huggingface.co/pyannote/segmentation-3.0
3. https://huggingface.co/pyannote/speaker-diarization-community-1 *(if using pyannote 4.x instead)*

### 3. Create a Read-Only Access Token
1. Go to https://huggingface.co/settings/tokens
2. Create a token with **Read** scope (and access to gated repos you accepted).
3. Export it **in your shell only — NEVER commit it to Git or paste it into config files**:

```powershell
$env:HF_TOKEN = "<your_hf_token_here>"
```

### 4. Run Local Diarization on the 17 Recordings

```powershell
.\.venv\Scripts\python.exe -m pipeline.cli --config config/default.yaml diarize --device auto
```

Outputs are written locally under `transcripts/diarized/` (`.json` + NIST `.rttm`).

## Overlap-Aware DER Evaluation

The pipeline evaluates speaker diarization against ground-truth references using **two** complementary approaches:
1. **Built-in frame-grid evaluator** (`pipeline/evaluation.py:evaluate_speaker_attribution`):
   - Permutation-invariant optimal speaker mapping (`scipy.optimize.linear_sum_assignment`).
   - Multi-speaker active sets per frame (`set[str]`), natively measuring **overlapping speech** errors without discarding overlap regions:
     - `missed_speech_ratio`
     - `false_alarm_ratio`
     - `speaker_confusion_ratio`
     - `diarization_error_rate_proxy = miss + false_alarm + confusion`
     - `speaker_attribution_accuracy`
2. **Optional `pyannote.metrics` (`DiarizationErrorRate`)**:
   - Once `pyannote.audio` is installed, you can run `pyannote.metrics.diarization.DiarizationErrorRate(collar=0.0, skip_overlap=False)` for **strict overlap-aware NIST-style DER** (and compare against `collar=0.25, skip_overlap=True` for forgiving non-overlap DER).

## Offline / Air-Gapped Option
For confidential recordings that must never hit Hugging Face at runtime, download the model weights once in an authorized environment, save them locally, and set `diarization.local_model_path` in `config/default.yaml`. No audio is ever uploaded to Hugging Face.
