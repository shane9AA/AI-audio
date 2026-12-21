# Phase 4 Comparison Report — ASR & Diarization Improvement

Generated: `2026-12-21`
Hardware: Windows 11, Python 3.12.4, NVIDIA GeForce GTX 1650 Ti (4,096 MiB VRAM), 15.84 GB RAM (`cuda 12` via `nvidia-cublas-cu12` / `nvidia-cudnn-cu12` / `nvidia-cuda-nvrtc-cu12`)
Pipeline Branch: `feat/audio-validation-pipeline` (HEAD: `c74e3b0`)
Muse Branch Monitored (Not Merged): `origin/acquisition/initial-2h-sample` (`5eb9634` — no new commits since Phase 3)
Phase 3 Preservation: `reports/PHASE3_REPORT.md`, `reports/pipeline_report.{json,csv}`, original WAVs, and `transcripts/reference/` are **untouched**.

---

## Executive Summary

1. **Disproved the Phase 3 Silero VAD hypothesis & found the real root cause:**
   - Silero VAD retained **`100.0%`** of both `hindi_062_hindi_ff_012` (`300.3 s`) and `hindi_063_hindi_ff_013` (`300.5 s`).
   - Exact **30 s / 60 s / 90 s** ASR gaps were caused by Whisper's internal 30-second window gates (**`no_speech_threshold=0.6`**, **`log_prob_threshold=-1.0`**, **`condition_on_previous_text=True`**). On `hindi_062`, `32/38` kept segments had `no_speech_prob > 0.6`.
   - Disabling those gates boosted far-field speech coverage from **`10.1%–42.9%` → `78.9%–90.3%`** and overlap coverage from **`8.5%–39.8%` → `81.9%–91.7%`** on `small` alone.
2. **Fixed a critical Devanagari normalization bug (`c74e3b0`):**
   - Python's `[^\w\s]` in `pipeline/evaluation.py` was stripping Devanagari combining marks/matras, artificially inflating `hindi_062` from `1,571` → `2,351` tokens.
   - Updated to Unicode general-category filtering (`P*`, `S*` only) while keeping `M*` marks intact. Re-scored Phase 3 baselines (read-only) in [baseline_rescored.json](file:///z:/AI-audio/reports/phase4/baseline_rescored.json) for a true apples-to-apples comparison.
3. **Full `Whisper large-v3` (`int8_float16`) FIT on the GTX 1650 Ti (4 GB VRAM, `3,062–3,090 MiB` peak) and delivered the largest accuracy gains:**
   - **`hindi_063_hindi_ff_013` (far-field):** WER **`89.67%` → `53.93%` (−35.74 pp)**, CER **`79.87%` → `44.09%` (−35.78 pp)**, del rate **`71.7%` → `35.9%` (−35.8 pp)**, coverage **`42.9%` → `97.5%`**, TS MAE **`7.09 s` → `4.53 s`**.
   - **`hindi_062_hindi_ff_012` (far-field):** WER **`94.21%` → `78.10%` (−16.11 pp)**, CER **`85.09%` → `67.82%` (−17.27 pp)**, coverage **`31.3%` → `85.5%`**, overlap coverage **`18.9%` → `82.3%`**, TS MAE **`6.68 s` → `4.51 s`**.
   - **`hindi_079_hindi_nf_008` (near-field):** `large-v3-turbo` achieved **WER `63.99%` / CER `44.91%`** at **`RTF=0.183` (5.5× real-time, `1,315 MiB` VRAM)** vs. `small_vad_off` at `80.53%` WER / `54.00%` CER.
4. **Diarization & overlap-aware DER:**
   - `pyannote.audio 3.4.0` + `pyannote.metrics 3.2.1` dry-run resolved cleanly; full Hugging Face auth steps documented in [PYANNOTE_SETUP.md](file:///z:/AI-audio/docs/PYANNOTE_SETUP.md).
   - Built overlap-aware evaluator [eval_diarization.py](file:///z:/AI-audio/scripts/eval_diarization.py). Because `HF_TOKEN` is **not set**, automated diarization remains honestly reported as `0/17 completed, 17 missing_prediction` in [diarization_eval.json](file:///z:/AI-audio/reports/phase4/diarization_eval.json) — **zero speaker labels fabricated**.

---

## Side-by-Side Comparison: Baseline vs. Phase 4 Experiments

*All WER/CER figures below use the fixed Devanagari Unicode normalizer so every row is strictly apples-to-apples.*

### A. Core Comparison on Key Benchmark Recordings

| Recording (Subset / SNR / Overlap%) | Config | WER | Δ WER vs. P3 | CER | Del Rate | Speech Cov | Ovlp Cov | TS MAE (s) | Latin Leaks | Zero-Dur Words | RTF |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`hindi_062_ff_012`** (Far / 13.5 dB / 17.3%) | P3 baseline (`small`, `vad=True`, gates on) | 94.21% | — | 85.09% | 79.2% | 31.3% | 18.9% | 6.68 | 3 | 74 | CPU |
| | E1: `small_vad_off` | 92.11% | −2.10 pp | 77.06% | 69.6% | 54.8% | 49.6% | 4.02 | 3 | 22 | 0.467 |
| | E2: `small_no_gates` | 85.81% | −8.40 pp | 62.37% | **43.5%** | 88.8% | 81.9% | **3.07** | 3 | 53 | 0.828 |
| | E3: `large_v3_turbo_no_gates` | 84.15% | −10.06 pp | 71.21% | 65.6% | **94.5%** | **89.2%** | 7.90 | 4 | 22 | **0.363** |
| | E4: **`large_v3_full_no_gates`** | **78.10%** | **−16.11 pp** | 67.82% | 63.3% | 85.5% | 82.3% | 4.51 | **2** | **18** | 1.620 |
| **`hindi_063_ff_013`** (Far / 20.1 dB / 10.4%) | P3 baseline (`small`, `vad=True`, gates on) | 89.67% | — | 79.87% | 71.7% | 42.9% | 39.8% | 7.09 | 0 | 37 | CPU |
| | E1: `small_vad_off` | 88.97% | −0.70 pp | 77.50% | 69.1% | 49.8% | 40.6% | 6.66 | 3 | 30 | 0.360 |
| | E2: `small_no_gates` | 82.97% | −6.70 pp | 64.60% | 46.8% | 78.9% | 91.7% | 4.63 | 4 | 54 | 0.559 |
| | E3: `large_v3_turbo_no_gates` | 61.43% | −28.24 pp | 51.02% | 41.6% | 92.4% | **96.0%** | 7.00 | 6 | 12 | **0.295** |
| | E4: **`large_v3_full_no_gates`** | **53.93%** | **−35.74 pp** | **44.09%** | **35.9%** | **97.5%** | 84.1% | **4.53** | 5 | **6** | 1.530 |
| **`hindi_079_nf_008`** (Near / 64.2 dB / 11.1%) | E1: `small_vad_off` | 80.53% | — | 54.00% | 38.5% | 88.1% | 72.5% | **3.04** | 3 | 12 | 0.378 |
| | E3: **`large_v3_turbo_no_gates`** | **63.99%** | — | **44.91%** | **36.7%** | 96.3% | 77.6% | 5.02 | **0** | **5** | **0.183** |
| | E4: `large_v3_full_no_gates` | 65.13% | — | 47.62% | 38.8% | **99.3%** | **82.0%** | 4.68 | **0** | 10 | 0.754 |
| **`hindi_059_ff_009`** (Far / 11.9 dB / 26.2%) | E1: `small_vad_off` | 97.94% | — | 95.43% | 94.5% | 10.1% | 8.5% | 5.96 | 0 | 27 | 0.396 |
| | E2: **`small_no_gates`** | **92.61%** | — | **78.00%** | **63.6%** | **90.3%** | **90.0%** | **5.44** | 15 | 120 | 0.707 |

### B. Full 7-Recording `small_vad_off` Sweep (Experiment 1, All Hindi Files)

| Recording | Subset | SNR (dB) | Overlap% | WER | CER | Del Rate | Speech Cov | Ovlp Cov | TS MAE (s) | Latin Leaks | Zero-Dur Words | RTF |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `hindi_058_ff_008` | Far field | 11.73 | 24.4% | 92.95% | 84.33% | 78.6% | 35.1% | 33.2% | 4.77 | 7 | 34 | 0.438 |
| `hindi_059_ff_009` | Far field | 11.91 | 26.2% | 97.94% | 95.43% | 94.5% | 10.1% | 8.5% | 5.96 | 0 | 27 | 0.396 |
| `hindi_062_ff_012` | Far field | 13.50 | 17.3% | 92.11% | 77.06% | 69.6% | 54.8% | 49.6% | 4.02 | 3 | 22 | 0.467 |
| `hindi_063_ff_013` | Far field | 20.14 | 10.4% | 88.97% | 77.50% | 69.1% | 49.8% | 40.6% | 6.66 | 3 | 30 | 0.360 |
| `hindi_079_nf_008` | Near field | 64.16 | 11.1% | 80.53% | 54.00% | 38.5% | 88.1% | 72.5% | 3.04 | 3 | 12 | 0.378 |
| `hindi_080_nf_009` | Near field | 52.46 | 4.5% | 78.68% | 60.61% | 45.4% | 71.9% | 54.9% | 2.25 | 4 | 20 | 0.358 |
| `hindi_081_nf_010` | Near field | 44.41 | 17.8% | 86.49% | 73.17% | 61.5% | 58.6% | 59.9% | 3.65 | 1 | 26 | 0.516 |

*English reference anchor (unaffected by Devanagari bug):* `MTG_30830_sc_meetup_0_ch0.wav` (`faster-whisper base`, `vad=True`): WER **`14.48%`**, CER **`8.74%`**, del rate **`5.0%`**, TS MAE **`1.30 s`**.

---

## Root-Cause Analysis: Why Far-Field Overlapping Hindi Speech Was Dropped

Diagnostic check comparing reference union speech, Silero VAD output, and Phase 3 ASR output:

| File | Ref Union Speech | Silero VAD Kept | Phase 3 ASR Covered | Single-Spk Cov | Overlap Cov | Gaps > 10 s (Exact 30 s Multiples) | Kept Segs w/ `no_speech_prob > 0.6` |
|---|---:|---:|---:|---:|---:|---|---:|
| `hindi_062_ff_012` | 295.4 s (98.4%) | **300.3 s (100.0%)** | 93.9 s (31.3%) | 35.5% | **18.9%** | `(9.8, 39.8, 30.0)`, `(53.9, 83.9, 30.0)`, `(109.7, 169.7, 60.0)`, `(215.6, 291.5, 75.9)` | **32 / 38** |
| `hindi_063_ff_013` | 296.8 s (98.8%) | **300.5 s (100.0%)** | 129.0 s (42.9%) | 43.9% | **39.8%** | `(0.0, 30.0, 30.0)`, `(42.3, 74.2, 31.9)`, `(111.9, 202.2, 90.3)`, `(259.6, 273.4, 13.8)` | **9 / 12** |

1. **Not Silero VAD:** Silero kept 100% of both recordings.
2. **Primary cause:** Whisper's internal 30-second window thresholds (`no_speech_threshold=0.6`, `log_prob_threshold=-1.0`, `condition_on_previous_text=True`) classify noisy, overlapping far-field Hindi as non-speech and skip entire 30 s / 60 s / 90 s windows.
3. **Overlap compounding effect:** Even when decoded, single-channel mixed audio with 2–3 simultaneous speakers (up to `26.2%` overlap in `hindi_059`) causes Whisper to emit only one dominant voice per window — keeping a residual **35–63% deletion floor** even at `85–99%` timeline coverage. Solving that floor requires **speech separation / target-speaker extraction or per-speaker stem capture** (plus Hindi-specialized ASR).

---

## Hindi-Optimized ASR Model Investigation (Hugging Face Verified)

| Model | License | Gated | Size | Downloads | Status / Fit for This Project |
|---|---|---|---:|---:|---|
| `Systran/faster-whisper-large-v3` | MIT | No | 3.09 GB | 1.99M | **Tested (E4):** Best far-field Hindi accuracy (`53.93%` WER on `063`, `78.10%` on `062`), fits in 4 GB VRAM (`3.09 GiB`, `RTF=0.75–1.62`) |
| `deepdml/faster-whisper-large-v3-turbo-ct2` | MIT | No | 1.62 GB | 361k | **Tested (E3):** Best speed/accuracy balance (`63.99%` WER / `44.91%` CER on near-field at **`RTF=0.183`**, `1.32 GiB` VRAM) |
| `ai4bharat/indic-conformer-600m-multilingual` | MIT | **Yes (`auto`)** | 2.56 GB | 149k | Blocked unauthenticated — strong next candidate once `HF_TOKEN` is set & license accepted (requires NeMo/ONNX wrapper) |
| `ai4bharat/indicwav2vec-hindi` | Apache-2.0 | **Yes (`auto`)** | — | 10.4k | Blocked unauthenticated — CTC Hindi model, no built-in punctuation/code-mixing decoder |
| `vasista22/whisper-hindi-medium` / `large-v2` | Apache-2.0 | No | — | 630 / 2.0k | Public Hindi fine-tunes; need CTranslate2 conversion or `transformers` runner to benchmark |
| `Oriserve/Whisper-Hindi2Hinglish-Prime` | Apache-2.0 | No | — | 2.1k | Public Hindi-to-Hinglish (Romanized) fine-tune; requires Romanization-aware reference normalization for fair WER |

---

## Diarization Setup & Overlap-Aware DER Status

- **Setup guide:** [PYANNOTE_SETUP.md](file:///z:/AI-audio/docs/PYANNOTE_SETUP.md)
- **Dependency check:** `pyannote.audio 3.4.0` and `pyannote.metrics 3.2.1` dry-run cleanly with zero conflicts against `numpy 2.5.5`, `librosa`, and `faster-whisper`.
- **Auth blocker:** `HF_TOKEN` is **not set**, and `pyannote/speaker-diarization-3.1` + `pyannote/segmentation-3.0` are gated on Hugging Face.
- **Evaluator ready:** [eval_diarization.py](file:///z:/AI-audio/scripts/eval_diarization.py) supports both our built-in multi-speaker overlap-aware frame-grid DER and `pyannote.metrics.diarization.DiarizationErrorRate(collar=0.0, skip_overlap=False)`.
- **Current measured result:** `0 / 17 completed, 17 missing_prediction` ([diarization_eval.json](file:///z:/AI-audio/reports/phase4/diarization_eval.json)).

---

## Saved Phase 4 Artifacts
- [PHASE4_COMPARISON_REPORT.md](file:///z:/AI-audio/reports/phase4/PHASE4_COMPARISON_REPORT.md) (this report)
- [experiments.json](file:///z:/AI-audio/reports/phase4/experiments.json) / [experiments.csv](file:///z:/AI-audio/reports/phase4/experiments.csv) (16 full experiment runs)
- [baseline_rescored.json](file:///z:/AI-audio/reports/phase4/baseline_rescored.json)
- [diarization_eval.json](file:///z:/AI-audio/reports/phase4/diarization_eval.json) / [diarization_eval.csv](file:///z:/AI-audio/reports/phase4/diarization_eval.csv)
- Per-run transcripts: `reports/phase4/transcripts/{small_vad_off,small_no_gates,large_v3_turbo_no_gates,large_v3_full_no_gates}/`
- Scripts & docs: [run_phase4.py](file:///z:/AI-audio/scripts/run_phase4.py), [eval_diarization.py](file:///z:/AI-audio/scripts/eval_diarization.py), [PYANNOTE_SETUP.md](file:///z:/AI-audio/docs/PYANNOTE_SETUP.md)

## Recommended Next Steps
1. Set `HF_TOKEN` (after accepting gated terms) to run **both** `pyannote/speaker-diarization-3.1` (overlap-aware DER on all 17 recordings) **and** `ai4bharat/indic-conformer-600m-multilingual` (Indic-native Hindi ASR benchmark).
2. Update default Hindi production config to `no_speech_threshold=None`, `log_prob_threshold=None`, `condition_on_previous_text=False` with **`large-v3`** (maximum accuracy) or **`large-v3-turbo`** (5× faster real-time throughput).
3. For future commercial Hindi/Hinglish acquisitions, require **per-speaker stems/channels** (as noted in Muse's RFQ spec) to eliminate the single-channel overlap deletion floor.
4. Close commercial licensing gaps (consent documentation, non-benchmark Hindi training set, native 48 kHz audio).
