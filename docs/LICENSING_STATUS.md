# Licensing & Provenance Status

## Current Status: Muse Research Reviewed — Awaiting Audio Acquisition

Reviewed on `2026-12-21` from GitHub remote `https://github.com/shane9AA/AI-audio.git`:
- `origin/main` (`4c61a0f`): `agent.md` (shared project rules)
- `origin/research/dataset-sources` (`5e1fe1e`):
  - `research/dataset_sources.csv` (29 sources/providers)
  - `research/licensing_research.md`
  - `research/source_comparison.md`

Neither branch contains actual audio files, an acquisition manifest, or authorized download links yet. Neither branch has been modified or merged.

## Summary of Muse's Licensing Findings

- **No single free dataset meets every requirement at once** (Hindi/Hinglish + natural multi-speaker + diarization + verbatim transcripts + timestamps + overlap + 48 kHz WAV/FLAC + clear commercial rights + consent docs).
- **Open rights-clean validation candidates (16 kHz):**
  - `Indic DiarBench` Hindi near/far-field (8.2 h, CC BY 4.0 card, human speaker-attributed segment transcripts, 16.6% overlap) — **holds:** benchmark/test split (training contaminates eval) and exclude YouTube-sourced in-the-wild subset until provenance is itemized.
  - `AMI`, `ICSI`, `NOTSOFAR-1`, `CHiME-6`, `DiPCo` — English meeting/dinner-party corpora (archive exact downloaded `LICENSE` file; CHiME-6 shows CC BY vs CC BY-SA discrepancy across mirrors).
- **Native 48 kHz commercial candidates (terms/samples pending RFQ/contract):**
  - `Appen ENI_ASR003` (en-IN, 143 h, 48 kHz mono WAV) — confirm speaker IDs/RTTM, verbatim QA, consent, redistribution.
  - `SpeechData.ai`, `DataCatalyst`, `AI Data Services` — made-to-order Hindi/Hinglish pilots; require vendor verification, consent audit, and signed contract before payment/approval.
- **Do NOT use for commercial training on current evidence:**
  - `DISPLACE`, `SPRING-INX`, `VoxConverse` YouTube audio, `LDC` non-member, `ELRA` template VAR, and unaudited call-centre corpora.

## Pipeline Enforcement

1. **Technical eligibility and commercial licensing eligibility are reported separately** (`technical_status` vs. `commercial_licensing_status` in JSON/CSV reports).
2. A technically clean recording is **never** marked `commercial_licensing_status: "approved"` unless:
   - `commercial_rights_verified: true`
   - `consent_verified: true`
   - `license` is known/non-empty (not restricted/noncommercial)
   - `license_url` or `evidence_url` documenting the rights is recorded
3. Benchmark/evaluation splits can be flagged with `is_benchmark_eval_split: true` to guard against training-data contamination.
4. `meets_target_duration_technical` and `meets_target_duration_commercial` remain `false` until actual processed, unique, non-duplicate recordings reach **≥ 2.0 hours (7,200 s)**.
