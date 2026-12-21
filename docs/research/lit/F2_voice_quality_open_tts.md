# F2: Voice quality, open TTS and voice cloning for EN + Castilian ES - 2026-12-21

Read-only research. Tags: [read page] = I opened the page; [abstract only]; [snippet] = search-result text only; [inference] = my reasoning. "Not found" means I looked and did not find it. The web-search budget ran out near the end, so some licence checks are snippet-level only.

## 0. Bottom line (5 lines)

1. The best-supported open, commercially licensed, cloning candidates for EN+ES on 8 GB are **Qwen3-TTS Base (Apache-2.0)** and **Chatterbox Multilingual V3 with its Spain-Spanish pack (MIT)**. Neither has any Castilian-specific listening evidence. Test both.
2. The public arena rankings do NOT test cloning with a user's own voice, and most do not test Spanish. They cannot decide this for us.
3. Several higher-ranked open models are non-commercial (Voxtral TTS, Fish S2 Pro, Higgs v3, XTTS-v2, F5 weights, Spark-TTS) or do not fit 8 GB (ZONOS2). Fine for research clips, not for a product.
4. Evidence on "TTS pace vs lip sync" is essentially absent [read, searched]. We must measure it ourselves (section 4, cheap).
5. EU: label AI voice/video, get written consent, keep logs (section 3).

## 1. Model table

Licence column is what the card/page says; "commercial?" is my reading, not legal advice.

| Model | Licence / commercial? | Languages; Spanish evidence | VRAM / speed | Cloning | Prosody control | Known failure modes / notes |
|---|---|---|---|---|---|---|
| **Qwen3-TTS 0.6B / 1.7B Base** (Jan 2026) | Apache-2.0 on HF card tag [snippet]; README states no licence [read page]. Likely commercial OK. | 10 langs incl. ES. Self-reported ES: WER 1.126, speaker sim 0.814 (highest of listed, vs ElevenLabs 0.615, MiniMax 0.762) [read page]. Trained on 5M+ h, per-language split not given [read page]. No MOS in paper [read page]. Castilian accent: **not found**. | No official figure. Third-party: 1.7B ~6-8 GB, 0.6B ~4-6 GB [snippet]. One single-author benchmark on a 6 GB RTX 4050: RTF 0.91 on GPU, 5.4 on CPU [snippet]. FlashAttention-2 does not work on Windows; community forks exist [snippet]. 2080 Super has no bf16 so use fp16 [inference]. | 3 s reference [read page]; text of the reference improves quality, `x_vector_only` mode is worse [read page]. | Natural-language style instructions; no explicit rate knob found [read page: arXiv]. | Japanese weakest [read page]. Cross-lingual accent behaviour not measured for ES [read page]. Slowest of three in the ES clone benchmark but best WER 1.2%, id 0.85 [snippet; one author, 4 speakers, Rioplatense]. Gave reference transcript to Qwen only (unfair) [snippet]. |
| **Chatterbox Multilingual V3** + **es-es / es-mx packs** (Resemble) | MIT [read page]. Project **retired Aug 2026: no support or updates**, weights stay public [read page]. | 23 langs. Six 500M "Single Language Pack" finetunes incl. **Spain Spanish (es-es)** and Latam [read page]. The es-es card gives no dataset, no benchmark, no mention of "Castilian" [read page]. Vendor claim: listeners preferred the Chatterbox family over ElevenLabs 63.75% (not stated whether V3) [read page]. | 500M params; VRAM **not stated** [read page]; should fit 8 GB [inference]. | ~10 s reference; clip should match the language tag; if accent leaks from the reference set `cfg_weight=0` [read page]. | `exaggeration`, `cfg_weight`; lower cfg_weight slows pace, higher exaggeration speeds it [read page]. | Earlier multilingual versions less stable (repetition, drift); V3 claims fewer [read page]. PerTh watermark in every output [read page] (helps AI Act marking, see section 3). Windows install not documented [read page]. |
| **Kokoro 82M v1.0** | Apache-2.0 [read page]. OK. | 8 langs; Spanish: 3 voices (ef_dora, em_alex, em_santa) [snippet + earlier repo note D6]. Castilian vs Latam: **not found**. | 82M params; CPU is fine [read page for size, snippet for CPU]. | **No cloning.** | Speed param only [inference]. | Fixed voices; not "your voice". |
| **XTTS-v2** | Coqui Public Model Licence: non-commercial [snippet]. Coqui defunct; idiap fork keeps code alive [snippet]. | 16 langs incl. ES [snippet]. | ~6 s ref [D6 note]. | yes | limited | Ranked low in arena (914) [read page]. |
| **F5-TTS** | Code MIT, weights CC-BY-NC (Emilia data) [snippet; D6]. Community Spanish finetune (jpgallegoar) tagged cc-by-nc-4.0 on card, "cc0" on another page: conflicting [snippet]. | Base is EN/ZH; ES only via finetune. In TTSDS2 (EN-centred benchmark) F5 is top-3 (91.16 vs MaskGCT 91.76) [read page]. | VRAM not found. | yes | speed factor | Not in the AA arena list [read page]. |
| **Fish Speech / OpenAudio** | S2 Pro: Fish Audio Research Licence, commercial needs written licence [snippet]. S1-mini: licence not checked. | S2 Pro lists "es", 80+ langs [snippet]. | 4B params, VRAM not found. | yes | tags | AA arena: S2 Pro 1101, S1-mini 1043 [read page]. |
| **Dia 1.6B** | Apache-2.0 [snippet] | **English only** [snippet] | ~10 GB per card; Vast says ~8 GB [snippet]. | yes, via audio prompt | non-verbal tags | Too big and EN-only for us. |
| **Orpheus 3B** | Apache-2.0 [snippet] | A Spanish+Italian research finetune exists (canopylabs/3b-es_it-ft-research_release), "beta" [snippet] | VRAM not found | not verified | emotion tags | Not tested by anyone I found for Castilian. |
| **Piper** | voices repo tagged MIT; current code GPL-3.0 [snippet; D6] | es_ES voices (davefx, sharvard, carlfm...) exist [snippet] | CPU, models 60-80 MB [snippet] | no | little | Robotic-ish [D6]. Same class as "computer voice" complaint. |
| **StyleTTS2** | MIT [snippet] | English-centric [inference] | small | weak | style | AA arena 884, near bottom [read page]. |
| **Zonos** | v0.1 Apache-2.0, 6 GB+ [snippet]. ZONOS2 Apache-2.0 on HF [read page] | v0.1 README: EN/JA/ZH/FR/DE [snippet]. ZONOS2 puts ES in "Tier 2" [read page] | ZONOS2 bf16 ~14.3 GiB: does **not** fit 8 GB; Linux only [snippet + read page] | ECAPA embedding [read page] | emotion/speed (v0.1) | Out for this laptop. |
| **VibeVoice** (MS) | MIT (third-party) [snippet] | TTS-1.5B code **removed** and weights "Disabled" by Microsoft; Realtime-0.5B is EN-only, ES "experimental" [snippet] | | | | AA 957 [read page]. Not a base to build on. |
| **Sesame CSM-1B** | Apache-2.0 tag, Llama backbone caveat [snippet] | English only [snippet; one table] | | yes | | Not verified further. |
| **IndexTTS2 / 2.5** | "bilibili Model Use Licence": commercial terms **not read** [read page] | 2.5 lists ZH/EN/JA/**ES**/AR; no Spanish result anywhere [read page] | ~6 GB, NVIDIA, Py 3.10-3.11 [read page] | single reference clip | 8-d emotion vector; `duration_factor` 0.5-2.0 (>1 slows) [read page] | Best pace control of the set; ES quality unknown. Long text split into segments: no cross-segment prosody [read page]. |
| **Spark-TTS** | CC BY-NC-SA per one page [snippet] | not found | | | | skip |
| **Higgs Audio v3 4B** | Boson research/non-commercial; separate commercial licence [snippet] | "100+ langs" claim; ES not confirmed [snippet] | weights 9.3 GB; no VRAM figure [snippet] | claims 100 langs | | AA 1032 [read page] |
| **Voxtral TTS 4B** (Mistral, Mar 2026) | CC BY-NC 4.0 [read page] | 9 langs incl. ES [read page] | >=16 GB GPU stated; community int4 ~3.7 GB [read page; snippet] | open weights ship 20 preset voices; cloning in open weights unclear [read page; snippet conflict] | | AA 1096 [read page] |
| **NVIDIA Magpie TTS Multilingual 357M** | NVIDIA Open Model Licence, commercial OK per NVIDIA [snippet] | 12 langs incl. ES [snippet] | small | **Not intended for zero-shot cloning** [snippet] | | AA 1060, tied with Kokoro [read page] |

Not examined: Phonon 31M, Ming-3.0-tts, Step Audio EditX, Maya1, Pocket TTS.

## 2. Human preference evidence

- **Artificial Analysis open-weights speech arena** [read page, undated, no language filter]: Fish Audio Drama 3 1279; Breeze TTS 2 1232; Ming-3.0-tts 1174; Phonon 31M (EN) 1105; Fish S2 Pro 1101; Voxtral TTS 1096; Magpie 357M 1060; **Kokoro 1060**; Maya1 1047; OpenAudio S1 Mini 1043; Higgs v3 1032; **Chatterbox 1021** (4,972 samples); Zonos-v0.1 1000 (anchor); VibeVoice 1.5B 957; OpenVoice v2 955; **XTTS-v2 914**; **StyleTTS2 884**. Qwen3-TTS, F5, IndexTTS2, Dia, Orpheus do not appear on the page I read (page may be truncated).
- Big caveats [inference from the page]: this is the "provider voice" board, i.e. built-in voices, not cloning from a user clip; no Spanish filter; top entries are API products; ranks tie within ~10-30 Elo. Kokoro (82M, CPU) beating Chatterbox here says presets are cheap to make pleasant, not that cloning is.
- **TTS Arena V2 (HF)**: I could not open the live board. One blog put Chatterbox at #12 with 1518 Elo and said no open model is in the top 10 [snippet]. Blogs disagree and one site withdrew its numbers because they could not be reproduced [read page]. Treat as unverified.
- **Spanish-specific:** no arena by language found. A 2025 dataset of 4,326 Spanish clips rated by 92 listeners (ITU-T P.807; Castilian 9 voices vs Rioplatense 23) exists, but systems are old (Polly, Azure, Tacotron-2 era), no XTTS/F5/Qwen [read page: arXiv 2507.01805]. Human speech scores 4.5-4.8 MOS there [snippet]. A NISQA model fine-tuned on it could be a free automatic naturalness screen; weights release not confirmed [read page].
- **TTSDS2** (20 open systems, 14 languages, 11k ratings; top MaskGCT, E2-TTS, F5) [read page]. Spanish rows and the newest models not seen.
- **Human vs clone vs generic voice** (Lavan et al., PLoS One, Sept 2025): 62% of real voices judged human; 58% of clones judged human (not significantly different); only 41% of fully synthetic generic voices judged human; clones used ~4 min of audio and commercial software [snippet].
- Net: no model has solid EN+ES human-preference numbers for cloning from a 10 s user clip. Our own test (section 5) is the evidence.

## 3. Voice conversion (record once, re-voice) and EU rules

| Tool | Licence | Notes |
|---|---|---|
| **Seed-VC** | GPL-3.0; repo archived 21 Nov 2025 [read page] | Zero-shot, 1-30 s reference, speech-to-speech; ~300 ms algorithmic delay, RTX 3060 Laptop figures; v2 does accent/emotion conversion; Spanish not listed [read page]. GPL is a product issue (copyleft). |
| **RVC** | MIT [read page] | Needs ~10 min of clean target-voice data to train; real-time 170 ms; languages not stated; VRAM not stated [read page]. Retraining per person. |
| **OpenVoice v2** | MIT [read page] | Tone-colour conversion; native EN/ES/FR/ZH/JA/KR; reference length not stated [read page]. Arena 955 [read page]. |
| **kNN-VC** | not read | Gains flatten past 5 min of reference; LibriSpeech/English evidence only [read page]. |

[inference] Voice conversion keeps the speaker's own rhythm and Castilian prosody (the source recording supplies it), so it may sound more natural than TTS for a cooperative user. But it needs a recording per script, which defeats text-in video-out. Hybrid: TTS clone for scripts, VC for hero lines.

EU / Spain, five lines (not legal advice):
1. AI Act Art 50(4): deployers of deepfake (realistic audio/video resembling an existing person) content must disclose it; applies from 2 Aug 2026; artistic/creative works get a lighter duty [read page].
2. Art 50(2): providers must mark outputs machine-readably; systems already on the market before 2 Aug 2026 have until 2 Dec 2026 [read page; snippet on Omnibus]. Resemble's PerTh watermark is one such mark [read page].
3. A voluntary Code of Practice on marking/labelling was reported final in June 2026 [snippet]. Details not read.
4. Spain: bill to replace LO 1/1982 sent to Congress 7 July 2026; would make unauthorised AI use of someone's voice or image for advertising an unlawful intrusion [snippet]. Treat as a bill, status after July unknown.
5. GDPR: a voice recording is personal data; whether a clone embedding is "biometric" special-category data: **not found**, so get explicit written consent covering purpose, platforms, duration and revocation [inference; see E1 note].

## 4. Does voice quality affect lip-sync? (evidence is thin)

- MuseTalk uses a frozen whisper-tiny encoder [snippet: repo/paper]. A real-time talking-head comparison found Whisper's advantage over other audio features shrinks on synthetic Amazon Polly voices [D6 note on arXiv 2411.13209, read there; I did not re-read]. Whisper log-mel is per-clip normalised, so loudness is mostly absorbed [inference, from D6].
- **TTS rate vs lip-sync: not found** as a controlled study [searched]. VisualTTS (2110.03342) scored lip-speech sync on synthetic speech with SyncNet, with no rate breakdown [snippet]. SyncNet itself is reported unstable and sensitive to crop and pose [snippet], which fits our own +1 offset finding.
- Speech science, for why rate could matter [snippet-level only]:
  - Taylor et al. 2014: speaking rate changes visual speech much more than audio [abstract only].
  - A paper cited in Tilak 2020 reports reduced lip-aperture gesture for /p/ at fast rates [snippet of a citation, original not seen].
  - Smith et al. 1995: normal and fast rates give more stable lip movement than slow ones [snippet]. So "slower is always better" is NOT safe.
- [inference] Mechanism for our Spanish closure problem: at 25 fps one frame is 40 ms; a short fast bilabial closure may span 1-2 frames, and Whisper-tiny's 20 ms-frame features get smoothed. Slower speech and short pauses before B/P/M might raise closure rate. Never measured by anyone I found; closure_metric.py makes it testable.
- Pace knobs exist: IndexTTS `duration_factor` 0.5-2.0 [read page]; Chatterbox `cfg_weight` / `exaggeration` [read page]; any model by time-stretching (ffmpeg atempo) [inference, but a time-stretch artefact can confound].
- **Cheap test (T-rate):** same 30 ES sentences, one voice, three paces (about 0.85x, 1.0x, 1.15x of natural, using the TTS's own control, not atempo), same face, tight paste. Outcome: closure rate on B/P/M, SyncNet offset/confidence, with the pre-registered rule. Add one pause-insertion arm (about 150 ms before bilabials). Pass: closure rate rises at least 5 points absolute with no sync loss.
- **Cheap control (T-voice):** same text, edge-tts vs cloned voice vs human recording; 05 already found voice changes sync score but not closure; check that holds for the new voices.

## 5. Ranked recommendation and listening-test design

**Rank 1: Qwen3-TTS-12Hz-1.7B-Base (fp16; fall back to 0.6B if 8 GB overflows) with owner's own 10-30 s recording plus its transcript as reference.** Why: Apache-2.0; ES speaker-sim best in its own table; 3 s cloning; fits 8 GB per third-party figures. Risks: Windows install without FlashAttention-2, 0.9 RTF, Castilian accent drift when reference is Castilian is untested, no explicit pace control.

**Rank 2: Chatterbox Multilingual V3, es-es pack for Spanish and the main/Turbo model for English, same reference clip.** Why: MIT, small, explicit Spain pack, pace/expression knobs, built-in watermark. Risks: project retired (no fixes), no benchmark for es-es, English and Spanish use different checkpoints (voice identity may differ between languages).

Reserve: IndexTTS2.5 (pace control, ES unknown, licence unread), Kokoro (zero-risk CPU fallback, not "your voice"). Baseline control: edge-tts.

**Test (pre-register before generating; RESEARCH_RULES: >=30 items per condition, matched, controls):**

- Items: 30 ES + 30 EN real-estate/physio sentences, 5-12 s, identical text across arms. The owner's real recording of the same sentences is the hidden anchor (record once; 60 sentences is about 8-10 min).
- Arms: A = Qwen3-TTS clone, B = Chatterbox clone (es-es / EN), C = edge-tts (control), R = real recording (anchor).
- Processing: same sample rate, loudness-matched to a common LUFS, no music, same silence trimming; audio only (no video), files randomised and renamed; seed fixed, one generation per item (no cherry-picking) plus a rule for hard failures (garble: count as loss, do not regenerate).
- Format 1 (primary): A vs B pairs, forced choice "which sounds more like a real person speaking naturally"; position randomised; 30 pairs per language. 5 raters x 30 = 150 judgements per language. Per-item majority across raters is the unit; sign test: 20/30 gives p=0.049, 21/30 p=0.021 one-sided [arithmetic].
- Format 2 (sanity): A-vs-C and B-vs-C pairs, and single-clip "human or AI?" for a mix of A, B, C, R (>=10 clips each), echoing Lavan [snippet].
- Objective side checks: Whisper-based WER per item; speaker-embedding similarity to reference; the Spanish NISQA model if obtainable.
- Raters: 5 volunteers; for ES they must be native Spanish speakers, ideally from Spain, and say so (accent judgement). Report that n=5 is a small panel.
- **Pass rules (stack goes forward):**
  1. Beats edge-tts in >=24/30 items per language (80%).
  2. "Human" label on >=50% of its clips (Lavan clone benchmark was 58%; generic AI 41%) for each language.
  3. WER no worse than 1.5x the real recording's WER, speaker similarity above the xtts-class floor [floor to be set from the real-vs-other-speaker anchor before running].
  4. Winner between A and B: >=21/30 items in one language, or both languages tie and the cheaper one (speed, install) wins.
  5. Any stack with a garble rate above 3/30 fails regardless of preference.
- Then run T-rate/T-voice on the winner (section 4), and only then put the winning voice into the lip-sync clips for a full audio+video blind test.

## What I could not verify

- Spanish/Castilian accent quality for any model: no Castilian listening test found. Whether Qwen3-TTS keeps a Castilian accent from a Castilian reference is untested.
- The es-es Chatterbox pack's data and quality (no benchmark); whether Chatterbox still installs cleanly on Windows.
- Exact VRAM for Qwen3-TTS fp16 on a 2080 Super, Chatterbox Multilingual, Orpheus, Fish, Higgs: only third-party estimates or none.
- Qwen3-TTS licence beyond the HF tag; IndexTTS licence terms; Spark-TTS, Seed-VC upstream, kNN-VC, F5-Spanish and OpenAudio-S1 licences are snippet-level or unread.
- Live TTS Arena V2 numbers, and the Artificial Analysis board's language coverage and date.
- Whether newer models (Phonon, Ming-3.0-tts, Step Audio EditX, Pocket TTS) are better or cheaper for ES.
- Any controlled study on TTS speaking rate or pauses vs lip-sync quality; the speech-kinematics papers are abstracts or snippets only.
- GDPR treatment of voice clones as biometric data; final text of the Spanish voice-rights bill; the content of the AI Act Code of Practice.
