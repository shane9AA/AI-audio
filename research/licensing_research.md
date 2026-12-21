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

## Phase 4: Commercial Audio Acquisition (2026-12-21)

**Ruling (Shane, 2026-12-21):** the initial 17 recordings passed technical validation, but **none is approved for commercial AI training or redistribution**. A dataset card or generic CC BY 4.0 claim is not approval. Approval requires evidence covering the actual recordings and the intended downstream use: recording-level provenance and speaker consent, plus explicit commercial training, redistribution and sublicensing rights. The manifest (`metadata/acquisition_manifest.csv`) now marks all 17 downloaded rows NOT APPROVED on that basis; licence fields remain factual, SHA-256 and durations unchanged. No outreach, sample request, form submission or purchase was made in Phase 4 research; no source below is approved.

Priorities: non-benchmark Hindi conversational audio; Hindi/Hinglish/Indian English; native 48 kHz WAV preferably 24-bit; separate speaker channels or reliable diarization; verbatim human-verified transcripts and timestamps; documented consent; explicit training + redistribution + sublicensing.

### Per-provider evidence table (official pages re-checked 2026-12-21; claim ≠ evidence)

| Provider / route | Pricing / minimum (official only) | Sample / pilot route (exact) | Specs claimed | Consent / rights position | Phase 4 verdict |
|---|---|---|---|---|---|
| SpeechData.ai Hindi (made to order) https://www.speechdata.ai/datasets/hindi | From **USD 65/audio hour**; minimum/pilot size/price NOT_PUBLISHED; human transcription inclusion ambiguous | Public 52 s excerpt https://www.speechdata.ai/samples/hindi-sample-excerpt.mp3 (evaluation only); full 10-min 48 kHz/24-bit sample via company-email form on Hindi page; quote form https://www.speechdata.ai/contact?request=quote&dataset=hindi&from=%2Fdatasets%2Fhindi ; hello@spirelight.net | No Hindi stock held; spontaneous 2-speaker native conversation, channel per speaker, pilot first; 48 kHz/24-bit guaranteed only for sample, not ordered product | Signed commercial-use consent + records for legal review claimed; no consent text or licence published; redistribution/sublicensing NOT granted publicly. Legal entity Spire Light ApS CVR 44262509, Valby DK; no named references. HF card claiming 2,000 h Hindi conflicts with official page | **Closest exact-spec Hindi/Hinglish pilot candidate; NOT approved** pending draft licence, consent template, minimum/pilot terms, all-in quote |
| AI Data Services Hinglish https://aidataservices.in/buy/hinglish-conversational-speech-dataset | Indicative bands only: 50 h ₹1,60,000–3,25,000; 250 h ₹7,60,000–15,43,750; 1,000 h ₹27,20,000–55,25,000; ₹3,200–6,500/h scripted/spontaneous; add-ons extra; paid pilot 10–20 h, fee credited within 90 days claimed; formal minimum NOT_PUBLISHED | Free ~30-min sample https://aidataservices.in/free-sample/hinglish (evaluation only, default scripted+spontaneous — must specify conversational); quote form https://aidataservices.in/quote ; exact email obscured on contact page | 2-speaker unscripted, separate channels, overlap/backchannel, verbatim Devanagari+Latin, utterance timestamps; captured 48 kHz/24-bit claimed but standard delivery **16-bit PCM WAV at target rate** | Written consent mapped to speaker/file IDs, audit under NDA claimed; perpetual transferable licence/IP transfer claimed for models; raw-audio redistribution/sublicensing unclear; no legal entity/address/team/references public | **High spec fit if proven; NOT approved** — entity/reference/consent/licence evidence and 24-bit master delivery are blockers |
| DataCatalyst https://www.datacatalyst.in/ | Pricing NOT_PUBLISHED (volume quote, 48 h scope claim); minimum NOT_PUBLISHED | Free conversational sample claimed on homepage (2-speaker, separated+merged, verbatim+clean, turn timestamps, 48 kHz/16-bit) and/or divyam@datacatalyst.in; older LinkedIn free 25 h offer: ASR annotations ~95%, internal only, no redistribution — verify if live | 12+ Indian languages claimed, Hindi named; no hours/speakers by language; 48 kHz/16-bit, WebRTC+dynamic mic, 14–16 kHz bandwidth, turn-level timestamps, human-verified <3% WER/CER claimed | Explicit AI-training consent, DocuSign claim, non-exclusive/exclusive options; no consent template, draft licence, or redistribution/sublicensing terms published; HF TTS sample DEL-1.0 prohibits commercial training/redistribution. Founder Divyam Bhatia, Jaipur; no legal entity/CIN/GST/references public | **Sample/quote candidate only; NOT approved** — inventory, 24-bit native chain, consent scope, entity legitimacy unproven |
| Appen ENI_ASR003 https://www.appen.com/data-catalog/audio-catalogue/eni-asr003 | Pricing/minimum/2 h slice NOT_PUBLISHED | Sample form https://www.appen.com/data-catalog/request-dataset-sample (NDA, most datasets); no official sales email published | 143 h en-IN, 2021, 2-person 5–15 min, mono 48 kHz WAV smartphone, fully transcribed/time-stamped; bit depth, native capture, speaker IDs/RTTM, verbatim/human QA NOT_PUBLISHED; 272 contributors is legacy-page only, unconfirmed | Generic claim: explicit consent, SOC 2/ISO 27001, standard licence perpetual non-exclusive commercial training; ENI-specific consent/licence and redistribution/sublicensing NOT_PUBLISHED. Appen Ltd ASX:APX est. 1996 — legitimacy strong, dataset evidence still required | **Credible Indian English catalogue candidate; NOT approved**; mono, not Hindi/Hinglish. Appen Hindi conversational HIN_ASR002 is 8 kHz telephony 2006; Hindi call-centre sets third-party, specs blank — high rights risk; no Hinglish item found |
| Karya (custom) https://www.karya.in/contact/ | NOT_PUBLISHED | Official contact page; conversational catalogue https://www.karya.in/data-catalogue/ (specs not extractable); sales@karya.in unverified | 22 Indian languages conversational claimed; Hindi hours/rate/channels/transcripts NOT_PUBLISHED | No public commercial licence/consent for conversational catalogue; HF releases non-commercial KPL | **Best negotiable bespoke route** for 48 kHz/24-bit Hindi+Hinglish with ownership/redistribution/sublicensing contracted; NOT approved |
| Shaip https://www.shaip.com/offerings/speech-data-catalog/hindi-dataset/ | NOT_PUBLISHED, per-hour quote | https://www.shaip.com/offerings/data-catalogs-licensing/ ; info@shaip.com | Hindi conversation subsets 8 kHz dual / 16 kHz mixed; Hinglish 5,000 h scripted monologue 44 kHz, not conversational | Consent-sourced claimed; sourcing-partner chain-of-title + redistribution/sublicensing unproven | Custom-collection enquiry only; off-shelf fails 48 kHz; NOT approved |
| Luel Hindi https://www.luel.ai/datasets/hindi-conversational-speech | NOT_PUBLISHED; prepaid per-minute, Licensed tier caps in buyer policy | Sample https://huggingface.co/datasets/Luel-ai/luel-conversational-speech-samples ; support@luel.ai | Native **48 kHz/16-bit stereo**, L/R speaker separation, diarization, word timestamps claimed; human-verified verbatim not stated; hours NOT_PUBLISHED | Published licence: non-exclusive, **non-sublicensable, non-transferable, no redistribution/publication**; consent withdrawal deletion clause | Technically closest ready Hindi; **fails redistribution/sublicensing** unless bespoke written exception; NOT approved |
| Sarvam / AI4Bharat provenance enquiry | NOT_PUBLISHED; no non-benchmark catalogue | https://www.sarvam.ai/contact-us ; support@sarvam.ai ; legal@sarvam.ai | Indic DiarBench Hindi 10.7 h, 16 kHz, benchmark evaluation design | CC BY 4.0 card/blog claim; per-recording consent/provenance/authority to sublicense not documented | Enquiry for recording-level evidence + non-benchmark 48 kHz supply; NOT approved |
| SPRING-INX / IIT Madras | Open-data presentation; pricing NOT_PUBLISHED | https://aikosh.indiaai.gov.in/home/datasets/details/spring_inx_hindi.html ; Prof. S. Umesh umeshs@ee.iitm.ac.in | ~2,000–3,400 h claimed, 16 kHz, monologue+mock conversational, code-mixed | AIKosh CC BY 4.0 vs paper public-domain/open-source ambiguity; agency chain/consent unpublished | Licence-confirmation only; fails 48 kHz/channels; NOT approved |
| Defined.ai / TELUS / ELRA / LDC | Defined/TELUS NOT_PUBLISHED; ELRA Hindi VAR €18,000 desktop / €16,200 mobile; LDC for-profit $34,000/$40,000 membership | sales@defined.ai ; telusdigital.com/contact/sales ; ELRA catalogue; ldc@ldc.upenn.edu | Defined Hindi call-centre 274 h telephony, Indian English dialogue 8 kHz; TELUS custom only; ELRA scripted 44.1 kHz 2005; LDC Hindi telephone 8 kHz | Defined DLA non-sublicensable/non-transferable; TELUS contract-only; ELRA VAR model-distribution limits; LDC no general redistribution | Do not meet combined spec + downstream rights; not recommended / fallback only |

### Concrete acquisition route ranking

1. **SpeechData.ai Hindi/Hinglish made-to-order pilot** — only route publicly combining non-benchmark Hindi, separate channels, signed-consent claim and a published starting price (USD 65/h). Blockers: minimum/pilot, draft licence, consent text, redistribution/sublicensing, references, HF contradiction.
2. **AI Data Services Hinglish/Hindi commission** — richest annotation claims and indicative INR pricing/pilot structure. Blockers: legal entity/references, 16-bit standard delivery vs 24-bit masters, raw-data redistribution/sublicensing, consent/licence documents.
3. **Karya bespoke collection** — negotiate exact spec + ownership/redistribution/sublicensing + consent evidence as contract deliverables. Blocker: everything unpublished; procurement from scratch.
4. **DataCatalyst sample/quote** — shape matches claims; free sample route exists. Blockers: inventory, WebRTC native-quality chain, 16-bit, entity/references, licence/consent documents.
5. **Appen ENI_ASR003** — ready Indian English 48 kHz catalogue from a listed vendor; sample under NDA. Blockers: mono, no Hindi/Hinglish, price/minimum/speaker labels/consent/redistribution unpublished.
6. **Luel bespoke-licence exception** — ready native 48 kHz stereo Hindi; only if redistribution/sublicensing exception + human-verified verbatim + 24-bit question resolved.
7. **Sarvam/AI4Bharat + SPRING-INX written confirmations** — could clear existing Hindi material for training/redistribution if rights holders evidence consent/provenance; still 16 kHz/benchmark or mock-conversation limits.
8. Shaip custom; Defined.ai/TELUS fallback; ELRA/LDC not recommended.

### Documented blockers common to all routes

- No provider publicly evidences all of: native 48 kHz/24-bit, non-benchmark Hindi/Hinglish conversation, separate channels/reliable diarization, verbatim human-verified timestamped transcripts, recording-level consent, and explicit commercial training **plus** redistribution and sublicensing.
- Redistribution/sublicensing of raw audio/transcripts is the decisive gap: unpublished (SpeechData.ai, DataCatalyst, Appen, Karya, Shaip), ambiguous (AI Data Services), or expressly prohibited on standard terms (Luel, Defined.ai, LDC, DataCatalyst HF sample).
- Consent is claimed everywhere and documented nowhere publicly: no consent template or recording-level manifest is available pre-outreach from any Phase 4 provider.
- Ready-to-send outreach messages for each route are in `research/phase4_outreach_pack.md`. Nothing has been sent; each recipient/form needs Shane's approval and identity details (company name, role, company email, billing entity) before use.
