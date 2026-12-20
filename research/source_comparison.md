# Source Comparison — Conversational Audio for Commercial AI Training

Research date: 21 December 2026 (Asia/Kolkata)
Requirement: first 2-hour sample of natural, unscripted, multi-speaker conversation
with distinguishable speaker identities, diarization, verbatim transcripts,
word/segment timestamps, pauses/interruptions/overlap. Languages preferred:
Hindi, Hinglish, Indian English, English. Format preferred: WAV/FLAC, 48 kHz,
16/24-bit PCM, original recordings, no synthetic TTS. Commercial AI training
rights must be explicit; restricted datasets must not be downloaded and access
controls must not be bypassed.

Full structured data: `dataset_sources.csv` (29 sources/providers).
Licence evidence and caveats: `licensing_research.md`.

## Headline finding

The market splits into three groups, and no source wins on every axis:

- **Rights-clean open corpora** (AMI, ICSI, NOTSOFAR-1, CHiME-6, DiPCo,
  Indic DiarBench) give diarization + transcripts + overlap today, but are
  English meeting/dinner-party audio at 16 kHz, except Indic DiarBench, which
  adds Hindi/code-mixed speech at 16 kHz with benchmark and YouTube-subset
  caveats.
- **48 kHz Indian-language commercial audio** exists (Appen en-IN smartphone
  catalogue; made-to-order Hindi/Hinglish pilots), but speaker labels, verbatim
  standards, consent records, and redistribution terms are not public and must
  be contracted and audited.
- **Technically ideal Indian corpora are restricted or ambiguous** (DISPLACE
  challenge terms; SPRING-INX licence ambiguity; call-centre corpora with
  unproven customer consent). These must not be used commercially on current
  evidence.

Practical consequence: build the first 2 hours as a **split sample** — open,
rights-clean conversation for immediate pipeline/diarization validation, plus a
small paid Hindi/Hinglish/Indian-English pilot at 48 kHz with contracted rights —
rather than pretending one source satisfies the whole specification.

## Ranking

Scoring is qualitative: fit to language, natural multi-speaker conversation,
diarization + verbatim transcript + timestamps, overlap, 48 kHz WAV/FLAC,
commercial rights clarity, sample availability, and consent documentation.

| Rank | Source | Why it ranks there | Main gap |
|---:|---|---|---|
| 1 | Indic DiarBench (Hindi near/far-field) | Only open Hindi/code-mixed multi-speaker corpus with human speaker-attributed segment transcripts and measured overlap (Hindi 16.6%); CC BY 4.0 card | 16 kHz; benchmark test split; exclude YouTube in-the-wild subset until provenance documented |
| 2 | Appen English (India) smartphone ENI_ASR003 | Ready-made 143 h Indian English two-person conversation, 48 kHz WAV, transcribed + time-stamped, ASR/TTS training licence claimed | Speaker IDs, verbatim/human QA, consent, price, redistribution terms unpublished; mono |
| 3 | SpeechData.ai Hindi pilot | Exact spec on paper: 48 kHz/24-bit, per-speaker channels + mix, human transcript option, consent records claimed, pilot-first, from USD 65/h | Made-to-order, no stock; verify vendor/references/contract |
| 4 | DataCatalyst Indic | Claims 48 kHz diarized verbatim Indic conversation with AI-training consent and exclusive option | Catalogue/provenance/references unverified |
| 5 | AI Data Services Hinglish | Best Hinglish spec claimed: verbatim Devanagari+Latin, overlap markers, 48 kHz capture, transferable licence claimed | Verify vendor; listed pilot ~50 h, ask for 2 h |
| 6 | AMI Meeting Corpus | Cleanest open English meetings: 100 h, manual transcripts, word timings, CC BY 4.0 | Scenario-elicited in part; 16 kHz; English only |
| 7 | ICSI Meeting Corpus | Real meetings, word-level speaker transcripts, CC BY 4.0 Edinburgh release | Old academic domain; 16 kHz; exclude digit-reading |
| 8 | NOTSOFAR-1 | Recorded meetings, CC BY 4.0, far-field devices, overlap conditions | Only 35 speakers; verify sample rate/transcript split; simulated set excluded |
| 9 | CHiME-6 | Hardest natural overlap: dinner parties in real homes, speaker IDs + transcripts | Licence mirror discrepancy (CC BY vs BY-SA); 16 kHz; noisy |
| 10 | DiPCo | Small but clean: CDLA-Permissive, human transcripts, close-talk + arrays | ~5.3 h, staged, employee volunteers, music sections |
| 11 | IndicVoices | CC BY 4.0 Hindi/Indian speech at scale, consent/ethics reported | Mostly monologue; conversational subset ~8 kHz; diarization not guaranteed |
| 12 | Defined.ai Hindi/Indian English | Published DLA allowing commercial model exploitation; free samples; human transcripts on listings | 8 kHz telephony; no redistribution/sublicensing; term/deletion clauses; hour-count inconsistencies |
| 13 | Shaip Hindi/Indian English/Hinglish | Large claimed catalogue incl. general conversation subsets | Terms/provenance unpublished; Hinglish may be scripted; audit named subset only |
| 14 | Earnings-22 | Human verbatim transcripts, speaker + token timestamps, accented English | Formal calls, little overlap, MP3, CC BY-SA |
| 15–16 | AISHELL-4 / AliMeeting | Excellent meeting diarization mechanics | Mandarin only; CC BY-SA |
| 17 | VoxConverse | Strong diarization/overlap labels | No transcripts; YouTube rights caveat — eval/stress only |
| 18 | Vaani | CC BY 4.0 Indian spontaneous speech at scale | Monologue image description; no diarization |
| 19 | SPRING-INX | Hindi code-mixed conversational potential | Licence ambiguity — hold until written confirmation |
| 20 | DISPLACE 2024/2026 | Best Indian code-mixed overlap domain match | Challenge terms; redistribution prohibited; not commercial |
| 21–23 | LDC Switchboard / Fisher / DIHARD III | Classic conversation/diarization corpora | Non-member licence noncommercial; membership cost; 8 kHz or no transcripts |
| 24 | ELRA Hindi | Licensed Hindi corpus | Scripted, expensive, VAR template restricts model availability |
| 25–26 | LibriCSS / Common Voice | Open and easy to obtain | Simulated/read single-speaker; fail core requirement |
| 27–29 | TELUS Digital / Karya / InfoFox AI | Custom scale or large claimed call-centre supply | Contract-only, ShareAlike-like catalogue terms, or high consent/PII audit burden |

## Recommended route to the first 2 hours

### Option A — immediate, free, rights-clean validation sample (do first)
Purpose: unblock ingestion, diarization, transcript, and timestamp validation
without waiting for procurement. This sample validates the pipeline; it is not
yet the commercial Hindi/Hinglish training asset.

- **1 hour Hindi/code-mixed:** Indic DiarBench Hindi near-field + far-field
  segments only (exclude in-the-wild). Keep recording_id grouping intact so
  speaker/channel conditions are realistic. Archive dataset card + CC BY 4.0
  licence snapshot. Flag in the manifest: benchmark/test origin — do not use
  these files later as held-out evaluation, and confirm training-use position
  with Sarvam/AI4Bharat before any commercial model training.
- **1 hour English meeting overlap:** AMI (manual transcripts, word timings) or
  CHiME-6/DiPCo for harder overlap. Archive licence file from the exact
  download (CHiME-6 mirror discrepancy).
- Expected format reality: 16 kHz WAV, segment timestamps for Hindi, word
  timings for AMI. Record the 48 kHz gap explicitly in the quality report
  instead of upsampling and pretending native 48 kHz.

### Option B — paid exact-spec pilot (the commercial sample)
Purpose: obtain licensable Hindi/Hinglish/Indian-English conversation at native
48 kHz with consent records. Run RFQs in parallel; buy the first that passes
sample + contract audit.

1. **Appen ENI_ASR003:** request 2-hour Indian English slice + sample transcript.
   Pass conditions: speaker IDs/RTTM or channel/turn labels, verbatim
   conventions, human QA evidence, consent summary, licence covering commercial
   AI training and model licensing, redistribution/sublicensing scope, price.
2. **SpeechData.ai Hindi pilot:** 2 hours, two native speakers per conversation,
   natural Hinglish code-switching, per-speaker stems + mix, 48 kHz/24-bit WAV,
   human verbatim transcript with segment + word timestamps, overlap/
   interruption/backchannel markers, consent records for legal review.
3. **AI Data Services / DataCatalyst:** same specification; require company
   verification, references, redacted consent record, and a sample with
   transcript before any payment. Ask AI Data Services for a 2-hour pilot below
   its listed 50 h pilot scale.

Suggested pilot composition if budget allows one paid order only:
**2 hours Hinglish/Hindi made-to-order** (Option B2/B3), because Indian English
conversation is already partially covered by open English corpora and Appen
catalogue audio, while natural Hinglish with overlap markers is the scarcest
asset. If Appen confirms speaker labels and clean terms quickly, a 1 h Appen
en-IN + 1 h Hindi/Hinglish pilot split is the lower-risk buy.

### Option C — fallback if 48 kHz is relaxed
Defined.ai Hindi dialogue/call-centre sample (free sample first) under its
published DLA, accepting 8 kHz telephony, no redistribution/sublicensing, and
legal review of term/deletion clauses. Shaip only as a named audited subset.
Do not fall back to DISPLACE, SPRING-INX, VoxConverse audio, or unaudited
call-centre corpora for commercial training.

## Specification to send every vendor (RFQ)

- 2 hours delivered audio (state whether pauses/silence count toward duration).
- Natural unscripted two-speaker conversation; Hindi/Hinglish with natural
  English code-switching and/or Indian English; multiple speaker pairs, balanced
  gender/age/region where possible; no reading, no TTS, no synthetic voices.
- WAV or FLAC, native 48 kHz, 16/24-bit PCM; mix plus per-speaker stems/channels
  where recording setup allows; no destructive noise suppression/loudness
  processing; original recordings preserved.
- Diarization: speaker IDs per segment, RTTM + JSON/CSV turn list.
- Transcript: human verbatim (fillers, false starts, repetitions preserved),
  native script plus Latin transliteration for Hinglish, segment timestamps and
  word-level timestamps, overlap/interruption/backchannel/laughter markers,
  stated QA process and error rate.
- Metadata: speaker demographics (consented), language mix estimate, device,
  environment, recording date, conversation topic category, consent status.
- Rights: commercial AI training + model licensing/sale, redistribution and
  sublicensing scope, affiliates/contractors, perpetuity/territory/exclusivity,
  consent records for audit, provenance warranty, PII handling, indemnity.
- Sample: at least 10 minutes with full transcript/labels before payment;
  state whether sample audio may be used for training or evaluation only.
- Price: per delivered hour including transcription/annotation, pilot terms,
  scale pricing to 50/200/1,000 hours, delivery time, acceptance/replacement
  criteria for files failing audio/annotation/rights checks.

## Gaps and risks

- **48 kHz gap:** open corpora are 16 kHz (AMI/ICSI/CHiME/DiPCo/Indic
  DiarBench) or 8 kHz conversational subsets (IndicVoices, telephony
  catalogues). Native 48 kHz currently means Appen en-IN catalogue or
  made-to-order recording. Upsampling 16 kHz audio does not create 48 kHz
  information and must not be represented as native 48 kHz.
- **Hinglish gap:** no open, rights-clean, diarized Hinglish conversation corpus
  with verbatim transcripts was found. Indic DiarBench Hindi includes English
  code-mixing; true Hinglish supply is commercial/custom or restricted
  (DISPLACE).
- **Consent documentation gap:** open corpora rarely publish consent forms;
  commercial claims of consent records must be audited with redacted samples.
  Call-centre audio carries the highest consent/PII risk.
- **Benchmark contamination:** Indic DiarBench, DISPLACE, DIHARD, Earnings, and
  NOTSOFAR evaluation splits lose evaluation value if trained on. Keep a
  manifest flag separating training sample files from any future eval set.
- **ShareAlike policy:** CC BY-SA sources (Earnings-22, AISHELL-4, AliMeeting,
  possibly CHiME-6 mirror) need an internal policy on adapted-dataset
  redistribution and model weights before inclusion in a commercial training mix.
- **Vendor claim risk:** several exact-spec offers come from small/new providers.
  Verify company registration, references, sample quality, consent records, and
  contract before payment; use pilot-first, milestone payment, and acceptance
  criteria.

## Next actions

1. Assemble Option A validation sample manifest (Indic DiarBench Hindi
   near/far-field + AMI/CHiME-6/DiPCo English) with licence snapshots; do not
   download restricted corpora.
2. Send Option B RFQs to Appen, SpeechData.ai, AI Data Services, and
   DataCatalyst with the specification above; request samples and draft licence
   terms.
3. Ask Sarvam/AI4Bharat about Indic DiarBench training use and in-the-wild
   provenance; ask SPRING Lab/IIT Madras for SPRING-INX licence confirmation;
   ask DISPLACE organisers only if a commercial licence path is worth pursuing.
4. Legal review: CC BY-SA model policy, Defined.ai DLA term/deletion, and any
   vendor contract against the clause checklist in `licensing_research.md`.
5. Engineering handoff: validate delivered files for native sample rate/bit
   depth, channel layout, speaker-label consistency, timestamp alignment,
   overlap markers, duplicates, and transcript verbatim quality before accepting
   the 2-hour sample.
