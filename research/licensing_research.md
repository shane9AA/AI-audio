# Licensing Research — Conversational Audio Datasets

Research date: 21 December 2026 (Asia/Kolkata)
Scope: existing datasets and commercial providers for a first 2-hour sample of natural,
multi-speaker conversational audio for commercial AI speech-model training.
Languages preferred: Hindi, Hinglish, Indian English, English. Preferred format:
WAV/FLAC, 48 kHz, 16/24-bit PCM, original recordings only.

Rule applied throughout: commercial training rights are claimed only where a licence
text or provider agreement explicitly supports them. A public download, a dataset
card badge, or a sales page is evidence to check, not proof by itself. Provider
claims are labelled as claims until a contract, consent record, and sample audit
confirm them.

This is research, not legal advice. Final acquisition should pass legal review of
the exact licence file or signed agreement for the exact files received.

## Bottom line

1. **No single free dataset cleanly satisfies every requirement at once**
   (Hindi/Hinglish + natural multi-speaker + diarization + verbatim transcript +
   timestamps + overlap + 48 kHz WAV/FLAC + clean commercial rights + consent
   records). The open corpora that are rights-clean are mostly English and 16 kHz.
   The Hindi/Hinglish material that matches the audio specification is mostly
   commercial, made-to-order, restricted, or licence-ambiguous.
2. **Best immediate open Hindi-shaped sample:** Indic DiarBench Hindi near-field +
   far-field (8.2 h of the 10.7 h Hindi total), CC BY 4.0 on the dataset card,
   human-corrected speaker-attributed segment transcripts, 16.6% Hindi overlap.
   Two holds before commercial training: it is a benchmark/test split, so training
   on it contaminates evaluation; and the in-the-wild subset is YouTube-sourced
   with no itemised source licences/consent, so exclude that subset until
   provenance is documented.
3. **Best ready-made 48 kHz commercial candidate:** Appen English (India)
   conversational smartphone (ENI_ASR003), 143 h, two-person conversations,
   48 kHz mono WAV, fully transcribed and time-stamped. Speaker IDs/RTTM,
   verbatim conventions, human verification, consent records, price, and
   redistribution/sublicensing terms are not published and must be confirmed.
4. **Best exact-spec Hindi/Hinglish pilot route:** a paid 2-hour made-to-order
   pilot (SpeechData.ai Hindi is the clearest published offer: 48 kHz/24-bit WAV,
   one channel per speaker plus mix, human time-aligned transcript when ordered,
   signed commercial-use consent records claimed, from USD 65/audio hour).
   DataCatalyst and AI Data Services claim similar exact-spec Hinglish/Indic
   products, but company scale, catalogue provenance, and references need
   verification before payment.
5. **Do not use for commercial training on current evidence:** DISPLACE
   (challenge terms, redistribution prohibited), SPRING-INX (licence ambiguity),
   VoxConverse underlying YouTube audio (third-party copyright, no transcripts),
   LDC corpora under the non-member licence (noncommercial only), ELRA Hindi
   under the template VAR licence without a negotiated model clause, and any
   call-centre corpus whose customer consent for third-party AI training is not
   documented.

## Licence families found

### CC BY 4.0 — commercially usable, attribution required
Creative Commons states CC BY material may be shared and adapted for any purpose,
even commercially, with attribution, a licence link, indication of changes, and no
additional restrictions.
Evidence: https://creativecommons.org/licenses/by/4.0/deed.en

Applies (per official release pages) to: Indic DiarBench, AMI signals/transcription
and some annotations, ICSI signals/transcription and some annotations, NOTSOFAR-1,
CHiME-6 current CHiME release, IndicVoices, Vaani main release.
Redistribution: permitted with attribution. Sublicensing is not needed; downstream
recipients receive the CC offer directly. Consent documentation is usually not
published with these corpora, so attribution and licence archiving are the
practical compliance steps, plus subset-level provenance checks where material is
aggregated from third parties (notably YouTube-sourced subsets).

### CC BY-SA 4.0 — commercially usable, ShareAlike on shared adaptations
Commercial sharing/adaptation is permitted with attribution, but shared Adapted
Material must be licensed under the same or a compatible licence.
Evidence: https://creativecommons.org/licenses/by-sa/4.0/

Applies to: Earnings-21/22, AISHELL-4, AliMeeting (OpenSLR record), and CHiME-6
as still listed on OpenSLR SLR150 (the current CHiME Hugging Face release states
CC BY 4.0 — archive the LICENSE file from the exact download used).
Open question for legal policy: whether trained model weights are "Adapted
Material" for ShareAlike purposes is not settled by the licence text alone.
Redistributing an adapted dataset (cleaned/merged/relabelled) under BY-SA is
clearly triggered; model-weight obligations need a written internal policy.

### CDLA-Permissive 1.0 — commercially usable with notice conditions
Grants use and publication of data, including computational use. Publishing data
requires providing the agreement/name/link, marking changed files, and preserving
credit/attribution. Results/models are not restricted the way the data is.
Evidence: https://cdla.dev/permissive-1-0/
Applies to: DiPCo Dinner Party Corpus (Zenodo record states CDLA-Permissive).

### CC0 1.0 — public domain dedication
Commercial use and redistribution permitted; no attribution legally required.
Mozilla Common Voice adds a datasheet condition not to attempt to identify
speakers. Evidence: https://commonvoice.allizom.org/en/terms
Limitation is technical, not legal: single-speaker clips, MP3, no diarization.

### LDC licences — non-member use is noncommercial
The LDC non-member agreement limits use to noncommercial linguistic education,
research, and technology development; if use results in a commercial product, the
user must join LDC as a for-profit member and pay applicable fees before release.
Redistribution outside the research group is prohibited.
Evidence: https://catalog.ldc.upenn.edu/license/ldc-non-members-agreement.pdf
LDC's March 2026 newsletter confirms for-profit membership is a prerequisite for
a commercial licence to almost all LDC databases.
Applies to: Switchboard-1 (LDC97S62), Fisher English, DIHARD III (LDC2022S14).
Conclusion: legally obtainable for commercial training only through paid
for-profit membership/commercial terms; poor value for a 2-hour sample given
8 kHz telephone audio (Switchboard/Fisher) or missing transcripts (DIHARD III).

### ELRA VAR commercial licence — model-distribution restriction in template
The ELRA VAR template grants internal research/technology development and
distribution/marketing of derivative products/services, but prohibits making all
or a substantial part of the resource public, enabling reconstruction, and making
language models based on the resource available to third parties in specified
ways. That last restriction must be negotiated explicitly for AI model licensing.
Evidence: http://catalogue.elra.info/static/from_media/metashare/licences/ELRA_VAR.pdf
Applies to: ELRA Hindi Speech Recognition Corpus desktop/mobile, listed at
EUR 18,000 / EUR 16,200. The corpus is also scripted/news/daily-dialogue prompts,
not established natural multi-speaker conversation. Not recommended.

### Challenge/restricted terms — not a commercial licence
DISPLACE 2024 requires registration and signed Terms & Conditions; files are
restricted; the FAQ states redistribution is not permitted; the release is
development/evaluation data with no training set provided. Zenodo metadata
showing CC BY conflicts with organiser terms and must not be relied on.
DISPLACE-M 2026 material is challenge-only, not to be shared with non-participants
without organiser consent.
Evidence: https://displace2024.github.io/ and https://zenodo.org/records/12512994
Conclusion: excellent technical fit (code-mixed Indian conversation, overlap,
speaker/language diarization) but not legally obtainable for commercial training
without a separate written licence from the organisers.

### Licence-ambiguous — hold
- **SPRING-INX:** AIKosh lists CC BY 4.0, the paper says open-sourced/public
  domain without naming a licence, and Hugging Face cards reportedly carry no
  licence. Commercial rights are not proven. Obtain written confirmation from
  SPRING Lab/IIT Madras for the exact Hindi conversational subset.
  Evidence: https://aikosh.indiaai.gov.in/home/datasets/details/spring_inx_hindi.html
  and https://arxiv.org/abs/2310.14654v2
- **LibriCSS:** code is MIT and source LibriSpeech is CC BY 4.0, but the licence
  for the re-recorded loudspeaker-replay audio is not clearly stated. It also
  fails the natural/unscripted requirement.
- **VoxConverse:** CC BY 4.0 is stated for the dataset while copyright remains
  with original YouTube video owners and "research purposes" wording appears.
  Annotations may be reusable; underlying audio is not clean commercial training
  material without legal review. No verbatim transcripts are supplied.
  Evidence: https://mm.kaist.ac.kr/datasets/voxconverse
- **Karya catalogue:** the Karya Private License allows commercial use/remix with
  attribution but requires modified material, including software-generated
  material, under identical terms — a ShareAlike-like clause that could reach
  models/outputs. An older public sample dataset is noncommercial ShareAlike.
  Custom contracts must carve out AI training and model ownership explicitly.
  Evidence: https://www.karya.in/data-catalogue/31/

## Source-by-source licensing notes

### Open datasets

**Indic DiarBench** — https://huggingface.co/datasets/sarvamai/indic-diarbench
~108 h, 22 Indian languages, Hindi 10.7 h, WAV 16 kHz mono, human-corrected
time-aligned speaker-attributed segment transcripts, speaker_id/start/end fields,
average overlap 12.8% (Hindi 16.6%). CC BY 4.0 on card. Limitations: benchmark
test split; in-the-wild YouTube subset provenance/consent not itemised; speaker
IDs are local/anonymised; clips sharing a recording_id are not independent.
Action: use near/far-field Hindi only, archive licence + card snapshot, ask
Sarvam/AI4Bharat whether training use and in-the-wild provenance are documented.

**AMI Meeting Corpus** — https://groups.inf.ed.ac.uk/ami/corpus/
100 h English meetings, close-talk/lapel/far-field arrays, manual orthographic
transcripts, word timings by forced alignment, 16 kHz WAV released (downsampled
from 48 kHz). Signals/transcription and some annotations CC BY 4.0. Signed consent
forms are not shared; released data is stated to be from consenting participants.
Action: cleanest open English meeting sample; attribute AMI project.

**ICSI Meeting Corpus** — https://groups.inf.ed.ac.uk/ami/icsi/
~70–72 h real research meetings, 53 speakers, word-level time-synchronised
transcripts (MRT/XML), 16 kHz 16-bit. Edinburgh release states CC BY 4.0 for
signals/transcription and some annotations. Action: obtain the Edinburgh CC BY
release, not a restrictive LDC copy; exclude digit-reading sections.

**NOTSOFAR-1** — https://huggingface.co/datasets/microsoft/NOTSOFAR
315 recorded meetings, 4–8 attendees, 35 unique speakers, single/multi-channel
devices. Repo states CC BY 4.0 in its Data License section. The separate
1,000-hour set is simulated and must not be counted as natural audio. Sample
rate, transcript format per split, and consent documentation need confirmation
from the downloaded DATA_LICENSE and files. Secondary tables sometimes misstate
the licence; archive the licence file from the actual download.

**CHiME-6** — https://huggingface.co/datasets/chimechallenge/chime6
~50 h, 20 dinner-party sessions, 4 participants, binaural + six 4-mic arrays,
16 kHz 16-bit WAV, time-aligned transcripts with speaker IDs. Licence discrepancy:
CHiME Hugging Face release states CC BY 4.0; OpenSLR SLR150 lists CC BY-SA 4.0.
Action: download from the CHiME release and archive its LICENSE.txt; if a BY-SA
copy is used, apply ShareAlike to shared adaptations.

**DiPCo** — https://zenodo.org/records/8122551
10 sessions, ~5.3 h, 4 Amazon employee volunteers, close-talk + 7-mic arrays,
human-labelled transcripts, 16 kHz 16-bit WAV, CDLA-Permissive. Small and staged,
with some background-music sections; consent forms not published. Enough for a
2-hour open English sample on its own.

**IndicVoices** — https://huggingface.co/datasets/ai4bharat/IndicVoices
CC BY 4.0, gated/auto-approved Hugging Face access, explicit participant consent
and ethics approval reported. But most audio is read/extempore monologue;
conversational subset is ~15% and reported at 8 kHz; diarization/RTTM and word
timestamps for conversational files are not guaranteed. Supplementary Hindi
speech, not a ready diarization sample.

**Vaani** — https://vaani.iisc.ac.in/
Main release CC BY 4.0, gated access, ~31,278 h across 105 languages/dialects,
~2,122 h transcribed. Primarily single-speaker image-prompted description; no
multi-speaker diarization. Check subset licences; some mirrored subsets may be
noncommercial.

**Earnings-21/22** — CC BY-SA 4.0, human verbatim-style transcripts, speaker
integer + token timestamps. Earnings-22: 119 h, 125 calls, accents from 27
countries. Formal finance domain, little overlap, MP3 with varied sample rates,
benchmark use, ShareAlike. Accented-English supplement only.

**AISHELL-4 / AliMeeting** — Mandarin meeting corpora, CC BY-SA 4.0 on OpenSLR
(SLR111 / SLR119), strong diarization/transcripts/overlap, 16 kHz-class audio.
Wrong language for this brief; useful only as supplementary diarization data.
One AliMeeting mirror states CC BY-NC; rely on the OpenSLR record and archive it.

**Mozilla Common Voice** — CC0, commercial use permitted, do-not-identify-speakers
condition. Single-speaker MP3 clips; fails conversation/diarization requirements.

### Commercial providers

**Appen** — https://www.appen.com/data-catalog/audio-catalogue/eni-asr003
English (India) conversational smartphone: 143 h, en-IN, two-person, 5–15 min
conversations, fully transcribed and time-stamped, mono 48 kHz WAV, mixed
home/car/public/outdoor conditions. Catalogue states datasets are licensed for
ASR/TTS training. Not published: speaker IDs/RTTM, timestamp granularity,
verbatim conventions, human verification, overlap labelling, consent records,
price, 2-hour slice availability, redistribution/sublicensing. Also listed:
English (India) telephony 67.5 h stereo 8 kHz; Hindi telephony 32.25 h stereo
8 kHz; Hindi call-centre ecommerce claimed 5,000 h with sparse public detail.
Action: RFQ for a 2-hour en-IN slice with transcript + speaker labels + consent
summary + licence terms in writing.

**SpeechData.ai** — https://www.speechdata.ai/datasets/hindi
States no Hindi stock today; recorded to order. 10-minute two-speaker sample,
WAV 48 kHz 24-bit, mix + one file per speaker, machine transcript in sample,
human time-aligned transcript when ordered, signed explicit commercial-use
consent records claimed for legal review, licence claimed to cover
training/evaluating ASR/TTS/voice AI, from USD 65/audio hour, pilot first.
A third-party card claiming 2,000 h in-stock Hindi conflicts with the official
page; treat as unverified. Action: verify company/references, get pilot contract
covering redistribution, affiliates/contractors, derivative models, voice-cloning
restrictions, retention/deletion, and whether the free sample itself may be used
for training (assume evaluation only until written otherwise).

**Defined.ai** — https://defined.ai/data-license-agreement
Published Data License Agreement: non-exclusive, non-sublicensable,
non-transferable licence; no disclosure/distribution to third parties without
prior written authorisation; commercial exploitation of models trained/tested/
benchmarked on the data is permitted if data is not made available and the model
does not output recognisable contributor content (e.g. TTS voices/avatars).
FAQ says free samples and perpetual licence; agreement term/termination/deletion
language must be reconciled in writing. Hindi/Indian English dialogue sets are
8 kHz 16-bit channel-separated WAV, human-transcribed on stated listings;
hour counts vary across similar listings, so pin exact dataset ID, hours,
transcript coverage, speaker labels, timestamps, and consent chain.

**Shaip** — https://www.shaip.com/offerings/speech-data-catalog/hindi-dataset/
Claims large Hindi catalogue (49,650 h across types; general-conversation subsets
500–2,000 h at 8 kHz dual-channel or 16 kHz/mixed), Indian English and Hinglish
offerings (one page lists Hinglish as scripted), consent-sourced data, flexible
licensing. No public price or licence terms; totals differ across pages and are
confirmed at scoping. Action: buy only a named, audited subset with provenance,
speaker IDs, timestamps, verbatim standard, consent records, and
redistribution/sublicensing terms in the contract.

**DataCatalyst** — https://www.datacatalyst.in/
Claims Indic conversational datasets, verbatim + clean transcripts,
speaker-separated/diarized 48 kHz audio, explicit AI-training consent,
non-exclusive or exclusive licensing. Catalogue hours, sample, price, and
contract terms not established. Verify company, references, and provenance.

**AI Data Services** — https://aidataservices.in/buy/hinglish-conversational-speech-dataset
Claims two-speaker unscripted Hinglish, separate channels, 48 kHz/24-bit capture,
16-bit PCM WAV delivery, verbatim Devanagari + Latin transcripts, utterance
timestamps, speaker-turn segmentation, overlap/backchannel/interruption markers,
consent audit records, perpetual transferable licence. Listed pilot scale starts
around 50 h with indicative pricing; ask whether a 2-hour pilot is possible.
Verify legitimacy, sample, and contract before ranking on claims alone.

**InfoFox AI** — https://infofoxai.com/
Claims very large call-centre/podcast corpora in Hindi/Indian English/Hinglish,
dual-channel WAV/FLAC, transcripts/diarization/RTTM, NDA samples, provenance and
DPDP-aligned consent documentation. Real customer-call audio is high privacy
risk; require source agreements proving consent covers third-party AI training,
PII handling, sample rate, transcript quality, and licence terms before ingesting
any sample.

**TELUS Digital / Karya** — custom collection/annotation providers. TELUS offers
speech collection and diarization/transcription annotation at enterprise scale;
no ready Hindi conversational catalogue or public licence established. Karya
offers Indian-language field collection; catalogue licence is ShareAlike-like
(see above). Both are contract-only routes; heavier sales cycle than a 2-hour
pilot needs.

## Consent, privacy, and India-specific checks

- Voice is biometric/personal data. For Indian speakers, collection and licensing
  should document consent purpose (AI training, commercial model licensing,
  redistribution to licensees), retention, withdrawal handling, and grievance
  process consistent with India's DPDP Act expectations. Ask vendors for the
  consent form text and a redacted sample record, not just a claim.
- Call-centre audio needs proof that both agent and customer consent (or another
  lawful basis) covers third-party AI training and onward licensing; a call-
  recording notice for quality purposes is not automatically AI-training consent.
- YouTube/broadcast-sourced subsets need itemised source licences; a dataset-level
  CC badge does not clear underlying third-party rights the aggregator may not hold.
- Benchmark/test splits (Indic DiarBench, DISPLACE, DIHARD, Earnings) should not
  be trained on if the same data will be used for evaluation claims.
- Keep a rights file per acquisition: licence text snapshot, download source/date,
  subset selection, attribution text, consent summary, contract, and any
  correspondence clarifying training/redistribution rights.

## Contract clauses to require from any commercial provider

1. Explicit right to train, fine-tune, evaluate, and commercially exploit AI
   speech models, including licensing/selling resulting models and outputs.
2. Redistribution and sublicensing scope: affiliates, contractors, cloud
   processors, and whether raw/derived audio or transcripts may be shared with
   model licensees (assume no unless written).
3. Perpetuity, territory, exclusivity/non-exclusivity, and survival of model
   rights after termination; deletion duties limited to raw data if required.
4. Consent warranty: speakers consented to commercial AI training and onward
   licensing; consent records available for audit; PII redaction standard.
5. Provenance warranty: original recordings, no synthetic TTS, no scraped
   third-party audio, no undisclosed subcontractor datasets.
6. Annotation spec: speaker IDs/RTTM, verbatim conventions, segment + word
   timestamps, overlap/interruption/backchannel markers, human verification and
   QA error rate, transcript formats (JSON/RTTM/TextGrid/CTM as applicable).
7. Audio spec: WAV/FLAC, 48 kHz, 16/24-bit PCM, channel layout (mix + per-speaker
   stems where available), no loudness/noise processing that destroys overlap.
8. Sample rights: whether free/paid samples may be used for training or only
   evaluation, and whether pilot audio carries full licence if purchased.
9. Indemnity for IP/privacy claims, audit rights, and remedy/replacement for
   files failing spec or rights checks.

## Open questions to close before acquisition

- Indic DiarBench: training-use position and in-the-wild provenance from
  Sarvam/AI4Bharat; near/far-field Hindi subset selection.
- Appen: speaker labels, verbatim/human QA, consent summary, 2-hour slice price,
  licence/redistribution terms for ENI_ASR003.
- SpeechData.ai / DataCatalyst / AI Data Services: company verification,
  references, pilot contract, consent records, sample training rights.
- Defined.ai: reconcile FAQ "perpetual" with DLA term/deletion; exact Hindi
  dataset hours/transcript coverage at 8 kHz.
- CHiME-6/NOTSOFAR-1: archive licence file from exact download; confirm sample
  rate and transcript availability per split.
- Internal policy: ShareAlike (CC BY-SA) position on trained model weights and
  on redistributing cleaned/merged datasets.

## Acquisition evidence (2026-12-21)

Actual audio was acquired for the initial 2-hour sample. Per-recording evidence, URLs, durations, hashes and rights are in `metadata/acquisition_manifest.csv`; attribution and caveats are in `audio/README.md`.

### Downloaded into `audio/raw/` (17 recordings, 121.85 minutes)

- **Indic DiarBench Hindi near/far-field** — 7 recordings, 60.03 minutes, 2–3 speakers each, 16 kHz 16-bit mono WAV, human-corrected speaker-attributed segment transcripts. Source: https://huggingface.co/datasets/sarvamai/indic-diarbench (Hindi `test-00000-of-00001.parquet`, 1,217,269,358 bytes, downloaded in full; WAV bytes extracted unchanged). Licence evidence: dataset card `license: cc-by-4.0`. Commercial training and redistribution are permitted by CC BY 4.0 with attribution. Holds: benchmark/test-split origin (training contaminates held-out evaluation), consent documentation not published on the card, speaker IDs local to each recording. In-the-wild YouTube-sourced subset was excluded.
- **NOTSOFAR-1 recorded meetings (train set)** — 10 recordings (MTG_30830–MTG_30839, sc_meetup_0 ch0), 61.81 minutes, 4 speakers, 16 kHz 16-bit mono WAV, ground-truth transcripts with speaker_id, segment and word timings. Source: https://huggingface.co/datasets/microsoft/NOTSOFAR. Licence evidence: `LICENSE.txt` in the dataset repository is the CC BY 4.0 legal code (copy saved at `metadata/transcripts/notsofar-1/LICENSE-CC-BY-4.0.txt`). Commercial training and redistribution permitted with attribution. Holds: same 4-speaker group across selected meetings, consent documentation not published.

### Evaluation-only, kept out of the commercial sample

- **SpeechData.ai Hindi excerpt** — 52-second, 48 kHz mono MP3 downloaded from https://www.speechdata.ai/samples/hindi-sample-excerpt.mp3 and verified locally. The Hindi page (https://www.speechdata.ai/datasets/hindi) states the sample is not a dataset for sale, the full 10-minute 48 kHz/24-bit WAV sample is sent on company-email request, Hindi is recorded to order, and pricing starts at USD 65 per audio hour. No commercial training or redistribution rights are granted for the excerpt. It was not committed to `audio/raw/`.

### Not acquired — exact blockers

- **Appen ENI_ASR003** (143 h Indian English, mono 48 kHz WAV, transcribed/time-stamped): https://www.appen.com/data-catalog/audio-catalogue/eni-asr003 — no direct download or sample; quote required. Speaker IDs, consent summary and redistribution terms unpublished.
- **DataCatalyst**: https://www.datacatalyst.in/ — free conversational sample by request only. The Hugging Face sample (DataCatalystAI/DataCatalyst_Multilingual_TTS_Sample) is single-speaker TTS utterances under an evaluation licence, not conversational commercial audio.
- **AI Data Services Hinglish**: https://aidataservices.in/buy/hinglish-conversational-speech-dataset — built to specification; free 30-minute sample at https://aidataservices.in/free-sample/hinglish is recorded to spec and licensed for evaluation only. Full commercial rights require paid delivery/pilot and contract verification.
- **AMI Meeting Corpus**: annotations archive returned HTTP 200, but the audio mirror (e.g. ES2002a.Mix-Headset.wav) returned HTTP 503 Service Unavailable on 2026-12-21. NOTSOFAR-1 supplied the English hour instead.
- **CHiME-6**: dev archive is 11,252,817,556 bytes at https://huggingface.co/datasets/chimechallenge/chime6/resolve/main/data/CHiME6_dev.tar.gz; not downloaded for the initial sample. Licence discrepancy (CC BY 4.0 on CHiME release vs CC BY-SA 4.0 on OpenSLR) still applies to whichever copy is used.

### Remaining gap

Duration gap to 2 hours: none (121.85 minutes acquired). Specification gaps remain: native 48 kHz, Hinglish/Indian-English, documented speaker consent, and a Hindi training set that is not a benchmark test split. Closing those requires a vendor pilot/quote (SpeechData.ai, Appen, DataCatalyst or AI Data Services) with contract terms covering commercial AI training, redistribution/sublicensing, consent warranty and annotation format.
