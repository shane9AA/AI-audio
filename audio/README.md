# Acquired audio sample

Initial 2-hour sample acquired 2026-12-21. Full per-recording rights, URLs, durations, sample rates, speaker counts, transcript paths and SHA-256 hashes are in `../metadata/acquisition_manifest.csv`.

## Contents

- `raw/indic-diarbench-hindi/` — 7 WAV files, 60.03 minutes of Hindi (English code-mixing), near-field and far-field, 2–3 speakers per recording, 16 kHz 16-bit mono. Source: Sarvam AI Indic DiarBench Hindi test split, https://huggingface.co/datasets/sarvamai/indic-diarbench — CC BY 4.0 per dataset card. In-the-wild (YouTube-sourced) subset excluded. Transcripts: `../metadata/transcripts/indic-diarbench-hindi/` (human-corrected, speaker-attributed, segment start/end times).
- `raw/notsofar-1/` — 10 WAV files, 61.81 minutes of English recorded meetings (train set, single-channel sc_meetup_0 ch0), 4 speakers, 16 kHz 16-bit mono. Source: Microsoft NOTSOFAR-1, https://huggingface.co/datasets/microsoft/NOTSOFAR — CC BY 4.0 per LICENSE.txt in the dataset repository (copy in `../metadata/transcripts/notsofar-1/LICENSE-CC-BY-4.0.txt`). Transcripts: `../metadata/transcripts/notsofar-1/` (speaker_id, segment and word timings).

Total downloaded: 17 recordings, 121.85 minutes (2.03 hours).

## Attribution

- Indic DiarBench by Sarvam AI / AI4Bharat, licensed CC BY 4.0: https://creativecommons.org/licenses/by/4.0/
- NOTSOFAR-1 by Microsoft, licensed CC BY 4.0: https://creativecommons.org/licenses/by/4.0/

Changes made: Indic DiarBench WAV bytes extracted unchanged from the Hindi parquet; NOTSOFAR-1 files downloaded unchanged. No resampling, editing or upsampling. Both sources are native 16 kHz, not 48 kHz.

## Caveats

- Indic DiarBench is a benchmark test split. CC BY 4.0 permits commercial use with attribution, but training on it contaminates it as a held-out evaluation set. Consent documentation is not published on the dataset card.
- NOTSOFAR-1 selected meetings share the same 4-speaker group; speaker diversity is low. Consent documentation is not published in the dataset repository.
- Native 48 kHz Hindi/Hinglish/Indian-English audio was not legally downloadable without a vendor quote, sample request or paid pilot. See the blocked/evaluation-only rows in the manifest (Appen ENI_ASR003, SpeechData.ai, DataCatalyst, AI Data Services) and `../research/licensing_research.md`.
