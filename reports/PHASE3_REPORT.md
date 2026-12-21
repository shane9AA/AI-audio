# Phase 3 Audio Validation & Evaluation Report (Full 2-Hour Sample)

Generated: `2026-12-21`
Pipeline Branch: `feat/audio-validation-pipeline` (HEAD: `5e8b2ba`)
Muse Branch Inspected (Not Merged/Overwritten): `origin/acquisition/initial-2h-sample` (`5eb9634`)

## Executive Summary

| Metric | Value |
|---|---|
| Total recordings verified & processed | **17** (7 Indic DiarBench Hindi + 10 NOTSOFAR-1 English) |
| Combined verified duration | **7,310.75 s (121.85 min / 2.0308 h)** |
| Progress vs. 2.0-hour target | **101.54%** |
| **`meets_target_duration_technical`** | **`true`** (17/17 `eligible`, 0 duplicates) |
| **`meets_target_duration_commercial`** | **`false`** (**0.00 h** commercially approved; consent docs pending) |
| SHA-256 manifest verification | **17 / 17 matched bit-for-bit (0 mismatches)** |
| Technical eligibility (`technical_status`) | **17 / 17 `eligible`** (0 warnings, 0 rejected, 0 integrity errors) |
| Commercial licensing (`commercial_licensing_status`) | **0 / 17 `approved`** (`17 / 17 pending_verification`) |
| Overall pipeline status (`overall_status`) | **15 `needs_review`**, **2 `rejected`** (`hindi_062`, `hindi_063` — ASR WER > 50% threshold) |
| Exact / near duplicates (136 pairs) | **0 exact**, **0 near** |
| Benchmark/eval split flagged | **7** (all Indic DiarBench Hindi recordings) |
| Reference transcripts available & converted | **17 / 17** (7 Hindi + 10 English) |
| Automated diarization (`pyannote.audio`) | **0 / 17** (`missing_dependency` — not installed & `HF_TOKEN` unset; **no labels fabricated**) |

> **Separation of Technical vs. Commercial Eligibility:** All 17 recordings pass technical audio validation (`16 kHz / 16-bit / mono PCM`, zero integrity errors, 0 duplicates). **None** are marked commercially approved yet because consent documentation is not published on either dataset card/repository, and all 7 Indic DiarBench files are benchmark/test-split items (training contaminates held-out evaluation).

---

## Per-Recording Validation Results (All 17 Recordings)

| Recording | Source | Lang | Dur (s) | Format / SR / Ch | Spk (Ref) | Clipping | SNR (dB) | Noise Floor (dBFS) | Silence | Tech Status | Licensing Status |
|---|---|---|---:|---|---|---:|---:|---:|---:|---|---|
| `hindi_058_hindi_ff_008.wav` | Indic DiarBench Hindi far-field | `hi` | 599.72 | `pcm_s16le` 16 kHz / 16b / 1ch | 3 | 0.0000% | 11.73 | -24.54 | 1.5% | `eligible` | `pending_verification` (eval) |
| `hindi_059_hindi_ff_009.wav` | Indic DiarBench Hindi far-field | `hi` | 600.40 | `pcm_s16le` 16 kHz / 16b / 1ch | 3 | 0.0000% | 11.91 | -26.46 | 2.2% | `eligible` | `pending_verification` (eval) |
| `hindi_062_hindi_ff_012.wav` | Indic DiarBench Hindi far-field | `hi` | 300.27 | `pcm_s16le` 16 kHz / 16b / 1ch | 2 | 0.0000% | 13.50 | -26.59 | 2.0% | `eligible` | `pending_verification` (eval) |
| `hindi_063_hindi_ff_013.wav` | Indic DiarBench Hindi far-field | `hi` | 300.51 | `pcm_s16le` 16 kHz / 16b / 1ch | 2 | 0.0000% | 20.14 | -42.16 | 12.9% | `eligible` | `pending_verification` (eval) |
| `hindi_079_hindi_nf_008.wav` | Indic DiarBench Hindi near-field | `hi` | 600.44 | `pcm_s16le` 16 kHz / 16b / 1ch | 3 | 0.0000% | 64.16 | -79.02 | 30.9% | `eligible` | `pending_verification` (eval) |
| `hindi_080_hindi_nf_009.wav` | Indic DiarBench Hindi near-field | `hi` | 600.22 | `pcm_s16le` 16 kHz / 16b / 1ch | 3 | 0.0000% | 52.46 | -70.56 | 27.8% | `eligible` | `pending_verification` (eval) |
| `hindi_081_hindi_nf_010.wav` | Indic DiarBench Hindi near-field | `hi` | 600.42 | `pcm_s16le` 16 kHz / 16b / 1ch | 2 | 0.0462% | 44.41 | -53.40 | 15.2% | `eligible` | `pending_verification` (eval) |
| `MTG_30830_sc_meetup_0_ch0.wav` | NOTSOFAR-1 train set | `en` | 362.08 | `pcm_s16le` 16 kHz / 16b / 1ch | 4 | 0.0000% | 29.00 | -51.77 | 28.3% | `eligible` | `pending_verification` |
| `MTG_30831_sc_meetup_0_ch0.wav` | NOTSOFAR-1 train set | `en` | 370.50 | `pcm_s16le` 16 kHz / 16b / 1ch | 4 | 0.0000% | 30.08 | -50.70 | 24.4% | `eligible` | `pending_verification` |
| `MTG_30832_sc_meetup_0_ch0.wav` | NOTSOFAR-1 train set | `en` | 378.13 | `pcm_s16le` 16 kHz / 16b / 1ch | 4 | 0.0000% | 28.90 | -49.11 | 21.0% | `eligible` | `pending_verification` |
| `MTG_30833_sc_meetup_0_ch0.wav` | NOTSOFAR-1 train set | `en` | 358.93 | `pcm_s16le` 16 kHz / 16b / 1ch | 4 | 0.0000% | 31.17 | -50.89 | 20.0% | `eligible` | `pending_verification` |
| `MTG_30834_sc_meetup_0_ch0.wav` | NOTSOFAR-1 train set | `en` | 362.23 | `pcm_s16le` 16 kHz / 16b / 1ch | 4 | 0.0000% | 27.96 | -47.16 | 16.8% | `eligible` | `pending_verification` |
| `MTG_30835_sc_meetup_0_ch0.wav` | NOTSOFAR-1 train set | `en` | 372.73 | `pcm_s16le` 16 kHz / 16b / 1ch | 4 | 0.0000% | 21.64 | -47.53 | 37.8% | `eligible` | `pending_verification` |
| `MTG_30836_sc_meetup_0_ch0.wav` | NOTSOFAR-1 train set | `en` | 372.35 | `pcm_s16le` 16 kHz / 16b / 1ch | 4 | 0.0000% | 25.63 | -45.95 | 20.2% | `eligible` | `pending_verification` |
| `MTG_30837_sc_meetup_0_ch0.wav` | NOTSOFAR-1 train set | `en` | 367.67 | `pcm_s16le` 16 kHz / 16b / 1ch | 4 | 0.0000% | 24.65 | -44.19 | 16.9% | `eligible` | `pending_verification` |
| `MTG_30838_sc_meetup_0_ch0.wav` | NOTSOFAR-1 train set | `en` | 393.44 | `pcm_s16le` 16 kHz / 16b / 1ch | 4 | 0.0000% | 27.20 | -48.09 | 25.2% | `eligible` | `pending_verification` |
| `MTG_30839_sc_meetup_0_ch0.wav` | NOTSOFAR-1 train set | `en` | 370.70 | `pcm_s16le` 16 kHz / 16b / 1ch | 4 | 0.0000% | 27.45 | -45.90 | 16.1% | `eligible` | `pending_verification` |

*Acoustic contrast:* Indic DiarBench **near-field** recordings (`hindi_079`–`hindi_081`) show **44.4–64.2 dB SNR** vs. **far-field** (`hindi_058`–`hindi_063`) at **11.7–20.1 dB SNR**. All 17 files are **native 16 kHz**, NOT native 48 kHz.

---

## Transcript Quality & Timestamp Accuracy (Evaluated Against Ground Truth)

| Recording | Model (Local CPU `int8`) | Detected Lang | Ref Words | Gen Words | WER (Gloss-Stripped) | WER (Raw w/Gloss) | CER | Sub / Del / Ins | TS MAE (s) | TS RMSE (s) | TS Max (s) |
|---|---|---|---:|---:|---:|---:|---:|---|---:|---:|---:|
| `MTG_30830_sc_meetup_0_ch0.wav` | `faster-whisper base` | `en` (1.000) | 1,195 | — | **14.48%** | — | **8.74%** | 82 / 60 / 31 | **1.302** | 1.782 | 5.720 |
| `hindi_062_hindi_ff_012.wav` | `faster-whisper small` | `hi` (0.969) | 2,351 | 329 | **88.26%** | 88.71% | **83.13%** | 218 / **1,853** / 4 | **6.678** | 10.074 | 27.019 |
| `hindi_063_hindi_ff_013.wav` | `faster-whisper small` | `hi` (0.966) | 1,764 | 328 | **84.18%** | 84.90% | **78.02%** | 188 / **1,282** / 15 | **7.089** | 9.625 | 23.442 |

**Critical ML Finding:** Mean WER across the 3 evaluated recordings is `62.31%`, driven entirely by massive **deletion errors** on far-field overlapping Hindi (`1,853 / 2,351 = 78.8%` deleted on `hindi_062`; `1,282 / 1,764 = 72.7%` deleted on `hindi_063`) when running `faster-whisper small` with `vad_filter=True` and default speech thresholds. On `hindi_062`, 3 segments also leaked English translations. Both Hindi far-field runs were therefore automatically flagged `overall_status: rejected` by the pipeline's `WER > 50%` gate — demonstrating real error catching, not masking.

Recommended next ASR step: test `vad_filter=False` and/or Whisper `large-v3` / IndicConformer on near-field (`hindi_079`–`081`) vs. far-field Hindi.

---

## Ground-Truth Speaker Dynamics, Transitions, Pauses & Overlap (All 17 Recordings)

| Subset | Recordings | Duration | Speakers | Ref Segments | Speaker Transitions | Pauses > 0.5 s | Overlap Intervals (≥0.05s) | Total Overlap | Overlap % of Speaker-Sec |
|---|---:|---:|---|---:|---:|---:|---:|---:|---:|
| Indic DiarBench Hindi | 7 | 60.03 min | 2–3 / rec | 899 | 656 | 146 | 656 | 720.95 s (12.02 min) | **17.5%** (range `4.5%–26.2%`) |
| NOTSOFAR-1 English | 10 | 61.81 min | 4 (shared group) | 1,816 | 1,293 | 171 | 1,253 | 642.90 s (10.72 min) | **15.4%** (range `1.4%–20.6%`) |
| **Total Combined** | **17** | **121.85 min** | — | **2,715** | **1,949** | **317** | **1,909** | **1,363.85 s (22.73 min)** | **16.4%** |

Automated diarization (`pyannote.audio`) remains `missing_dependency` (`HF_TOKEN` unset, package not installed); **no speaker labels were fabricated.**

---

## Duplicate Detection & Bugs Fixed on Real Audio

- **Exact SHA-256:** `17 / 17` match Muse's manifest bit-for-bit; **0 exact duplicates**.
- **Near-duplicate fingerprinting (136 pairs):** **0 matches** after upgrading [duplicates.py](file:///z:/AI-audio/pipeline/duplicates.py) (`6b08628`) from unaligned hash Jaccard to time-offset-aligned constellation voting (eliminating the real-audio false positive between `hindi_062` and `hindi_063`).
- **PyAV 19 / `faster-whisper 1.2.1` compatibility fix (`5e8b2ba`):** [asr.py](file:///z:/AI-audio/pipeline/asr.py) now decodes waveforms to 16 kHz mono float32 arrays via `librosa`.

---

## Licensing Status & Remaining Specification Gaps

- **Indic DiarBench Hindi (7 files, 60.03 min):** CC BY 4.0 per dataset card (YouTube in-the-wild subset excluded). **Holds:** benchmark/test split (`is_benchmark_eval_split: true`), consent documentation not published on dataset card.
- **NOTSOFAR-1 English (10 files, 61.81 min):** CC BY 4.0 per [LICENSE-CC-BY-4.0.txt](file:///z:/AI-audio/metadata/transcripts/notsofar-1/LICENSE-CC-BY-4.0.txt). **Holds:** same 4-speaker group across meetings (low speaker diversity), consent documentation not published.
- **Remaining specification gaps (per Muse's updated `research/licensing_research.md`):**
  1. Native **48 kHz** audio (all 17 acquired files are native 16 kHz)
  2. True **Hinglish / Indian-English** conversation with documented consent
  3. **Documented speaker consent records** & non-benchmark Hindi training data (requires vendor pilot/quote: Appen, SpeechData.ai, DataCatalyst, or AI Data Services)
  4. **SpeechData.ai 52 s excerpt** intentionally excluded from `audio/raw/` (evaluation-only, no commercial training rights).

## Output Artifacts
- [pipeline_report.json](file:///z:/AI-audio/reports/pipeline_report.json)
- [pipeline_report.csv](file:///z:/AI-audio/reports/pipeline_report.csv)
- [duplicates_report.csv](file:///z:/AI-audio/reports/duplicates_report.csv)
- [technical_failures.csv](file:///z:/AI-audio/reports/technical_failures.csv)
- [manifest.json](file:///z:/AI-audio/metadata/manifest.json)
- [provenance.json](file:///z:/AI-audio/metadata/provenance.json)
- Reference transcripts: `transcripts/reference/hindi_*.json` (7) and `transcripts/reference/MTG_*.json` (10)
- Generated ASR transcripts: `transcripts/generated/hindi_062_hindi_ff_012.{json,srt,txt}`, `hindi_063_hindi_ff_013.{json,srt,txt}`, `MTG_30830_sc_meetup_0_ch0.{json,srt,txt}`
