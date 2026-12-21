# F6 - Spanish visemes, audio features, datasets, closure-by-phoneme design (literature, 2026-12-21)

Tags: [read page] = I opened the page/PDF text and read the passage; [abstract only]; [snippet] = search-result summary only; [inference] = my reasoning; [computed] = arithmetic I did on sourced numbers. "Not found" = searched, nothing reliable. The web-search budget ran out mid-task, so some questions were not searched (listed at the end). PDF tables came out garbled; where I re-ordered columns I say so.

## 1. Spanish (Castilian) visual-speech facts

**Closure by context, the key evidence.** Parrell 2011, Laboratory Phonology 2(2):423-449 (EMA, 2 native northern-peninsular speakers, 4 and 6 repetitions per target, /aCa/-type items) [read page, PMC3703669]. Lip aperture (LA, mm; sensor distance, 0 = most constricted after normalisation):

| Context | /b/ | /p/ |
|---|---|---|
| phrase-initial | 1.4 | 1.3 |
| word-internal (phrase-medial) | 3.4 | 1.3 |
| word boundary (phrase-medial) | 3.5 | 1.4 |

- Phrase-medial voiced stops were "always spirantized" acoustically; voiceless ones always had full closure; phrase-initial /b/ generally full stop. Constriction duration phrase-medial: about 22 ms for /b/ and 40 ms for /p/; whole gesture about 79-83 ms medially vs about 219 ms phrase-initially. The paper gives no percentage of closed tokens and no closure threshold from data (its simulation calls LA <= 0 complete closure). [read page]
- Meaning for us: intervocalic /b/ stays about 2 mm more open than /p/, so a "closure" test cannot count it as a miss. /p/ and /m/ should still close. [inference] Two speakers only; nothing for /m/ found.
- Phrase-medial constrictions of 22-40 ms are about one video frame (40 ms at 25 fps). Even real 25 fps footage can show no closed frame for a medial /p/ if sampling falls between frames. The metric needs a +-1 frame search window and a real-footage baseline per class. [computed + inference]
- Other lenition snippets agree: approximant [b] most frequent in unstressed, word-medial, intervocalic position; "pure" vs "tense" approximant types exist [snippet, UCLA paper and a heritage-speaker paper]. Madrid vs Andalusia vs Basque proportions of /b d g/ stops: not found (Sola 2019 and Carrasco, Hualde and Simonet 2012 exist, not read).

**Viseme inventory.** Fernandez-Lopez & Sukno 2017 (arXiv 1704.08035; AV@CAR, 20 speakers, 380 train / 95 test sentences): optimal Spanish set = 20 visemes including silence, from a 28-29 phoneme list, giving 0.58 viseme and 0.47 phoneme accuracy [read page]. In their Table 2 (grid text, so cell adjacency read from layout) {m, p, b} are one viseme; the approximant /B/ ([beta]) is a separate cell; /f/ alone; {a, e, i} together; {o, u, w} together. The paper says /rr/, /f/, /b/ had "very few samples", while /B/ is in the inventory. [read page] That fits the idea that most Spanish /b/ tokens are approximants. [inference]
- They contrast English: 40-50 phonemes merged to 11-15 visemes (quoting Cappelletta & Harte 2011). Different methods and data, so "Spanish has more visemes" is NOT a safe claim. [read page; caution mine]
- /b/ and /v/ are one phoneme in Spanish (no lip-teeth contrast for spelled v); Spanish /f/ is the only labiodental. [snippet, Wikipedia-derived, from E3]
- Spanish vs English lip rounding, jaw opening, coarticulation (video or EMA): not found. A 2025 Interspeech EMA paper (Teplansky et al.) compares Spanish and English vowels in bilinguals; I did not read it. [snippet]

**Frequency and rate.**
- Guirao & Garcia Jurado 1990, Rev. quebecoise de linguistique 19(2): 163,861 phonemes, 74,460 syllables, 43,306 words from five contemporary Latin American plays (written text, phonemic transcription). Labials /b p m f/ = 9.5% of phonemes (stated in the article's articulatory-class table). Per-phoneme ranks (search snippet, OCR imperfect): /m/ 3.2%, /b/ 3.1%, /p/ 2.7%. [read page, garbled text; snippet for per-phoneme]. Not Castilian speech, not spoken.
- English comparison: Greenberg 1996 (Switchboard phones, snippet): [m] 2.51%, [p] 1.58%, [b] 1.49%, with closure [pcl] counted separately, so units differ. [snippet] Not comparable; no like-for-like English-vs-Spanish bilabial rate found.
- Rough rate [computed + inference]: 2.2 phonemes per syllable (163,861/74,460) times Pellegrino 7.82 syl/s = about 17 phonemes/s; times about 9% for /p b m/ = about 1.5 per second in careful Spanish. Three stacked approximations; treat as order of magnitude.
- Speech rate: Pellegrino, Coupe & Marsico 2011, Language 87(3), Table 1 (read speech, 6-10 speakers per language, same texts): Spanish 7.82 syllables/s vs English 6.19 (column order re-aligned by hand from garbled text; Mandarin 5.18 and Vietnamese 5.22 fit the known pattern). [read page] Spanish is about 26% faster in syllables/s [computed]. Spanish is "fast, low-density syllables" in the authors' words. Coupe et al. 2019 (17 languages, mean 6.63 syl/s) gives no per-language numbers in the text. [read page]

## 2. English-trained lip-sync models in Spanish; audio encoders

**Our two models.**
- MuseTalk report (arXiv 2410.10122v3): about 24 h of training data (HDTF 15.32 h + VFHQ 8.43 h after SyncNet filtering); Whisper-Tiny audio encoder via cross-attention; lists "multilingual support" as FUTURE work; no language claims; supplement notes mouth details are "not always well-preserved" and occasional jitter. [read page]
- LatentSync (arXiv 2412.09262): VoxCeleb2 + HDTF training; "Whisper" encoder (variant not named in the text I read); no multilingual claims. [read page] VoxCeleb2: 6,112 speakers, about 1.1 M utterances, speakers from 145 nationalities, "multilingual" but no per-language share in the text I extracted. [read page] So LatentSync's data is at least nominally more language-diverse than MuseTalk's. [inference]
- Direct per-language evaluation of MuseTalk or LatentSync: not found (consistent with A_closure_language_metrics.md). GitHub issues were not searched (budget ran out).

**Other published behaviour.**
- MTFB/MuEx (arXiv 2510.06612): English-centric talking-face models "perform well in English but unsatisfactorily in non-English"; blames English-dominated data; names SadTalker, AniPortrait and Hallo2 as failing; Spanish is one of 12 seen languages (no per-language hours in text); audio encoder not named. [read page]
- Talking Face Generation with Multilingual TTS (arXiv 2205.06421): Wav2Lip unseen-language outputs show "abrupt lip movements ... sudden closing of the mouth". [snippet; PDF over fetch size limit] Note: this is OVER-closing, the opposite of our complaint.
- PhoVis (WACV-W 2024) scores Wav2Lip on Spanish and Portuguese dubs; claims better language generalisation than SyncNet-style metrics. [snippet]
- Hindi/Bengali Wav2Lip scores vary by language; authors blame Western-accented English training data. [snippet]

**Which audio encoder generalises?** No paper tests encoders across languages in lip-sync. What exists:
- Whisper-tiny vs DeepSpeech/wav2vec2/HuBERT in NeRF talking portraits (arXiv 2411.13209): tiny gives the best sync on natural speech (6.97 and 7.31 sync score) and 80-90% faster processing, but on synthetic (Polly) voices it trails wav2vec2 and DeepSpeech (6.07 vs 6.16 and 6.32); HuBERT weakest at lip sync. English audio, three speakers, no multilingual test. [read page] HuBERT there is English-only pretraining (LibriSpeech/Libri-light). [read page]
- PASE (2504.05803): generic acoustic encoders are trained for phoneme classification, not viseme alignment (HuBERT separates /d/ vs /t/ although the lips look alike). Encoder swap: LSE-C 8.71 vs 7.66 HuBERT on NeRF; no language statement. [read page]
- wav2vec2, HuBERT, WavLM comparable for streaming avatars (DyStream); Whisper-large more natural than wav2vec2 (LongCat-Video-Avatar 1.5). [snippets]
- mHuBERT, XLS-R, phoneme posteriorgrams, WavLM in multilingual lip-sync: no evidence found. XLS-R/wav2vec2 only appear in MuEx related work. [read page]
- Summary [inference]: Whisper's one structural advantage for Spanish is multilingual pretraining; whether the 39 M tiny keeps enough of it is untested for lips.

## 3. Whisper-tiny specifics

- Training data (Whisper paper, arXiv 2212.04356, Appendix E): 680,000 h total; English ASR 438,218 h (65%); non-English ASR 117,113 h (17%, 96 languages); X-to-English translation 125,739 h (18%). Spanish is labelled at 11,100 h next to the name in the garbled pie-chart text; a 2026 arXiv paper (2609.11772) lists 11,000. About 1.6% of the total [computed]. [read page, garbled figure; one secondary agrees]
- Architecture: tiny = 4 layers, width 384, 6 heads, 39 M parameters. Log-Mel 80 channels, 25 ms window, 10 ms stride, second conv stride 2, so 20 ms per encoder step = 50 Hz. [read page]
- Zero-shot WER, MLS (Table 10, read-speech audiobooks; columns re-ordered alphabetically, which matches large-v2's 6.2 English / 4.2 Spanish): tiny Spanish 19.2, English 15.7; large-v2 Spanish 4.2, English 6.2. [read page + computed] Tiny loses about 4.6x on Spanish going from large-v2 to tiny but about 2.5x on English. Small capacity hurts Spanish more in word recognition. [computed + inference] WER is not phonetic detail; no probing paper found.
- MuseTalk usage [read page, audio_processor.py and audio2feature.py]: audio at 16 kHz, split into 30 s segments (Whisper pads to 30 s); `hidden_states` of all 5 layers (embedding + 4 blocks) stacked; per video frame at 25 fps a window of 10 encoder steps (audio_padding left 2, right 2: 2*(2+2+1)), i.e. 200 ms, advancing 2 steps per frame; left zero-padding of 4 steps, so frame i sees steps 2i-4 to 2i+5, about -80 ms to +100 ms around the frame. Result: 50 vectors x 384 per frame. The encoder itself is bidirectional over the full 30 s, so features carry longer context than the window. [read page + inference]
- Fast speech [computed]: 200 ms window holds about 1.6 Spanish syllables (7.82/s) vs about 1.2 English (6.19/s), so the Spanish window mixes neighbouring syllables more and a 22-40 ms medial closure is 1-2 encoder steps. Any tiny-specific fast-speech evidence: not found.
- Short clips: our 3 s clips are 10% of Whisper's 30 s input and the rest is padding; effect on features untested in sources. [inference]

## 4. Spanish audiovisual datasets

| Dataset | Content | Licence / access (what I read) |
|---|---|---|
| MuAViC (Meta) | 1,200 h, 9 languages; Spanish AV-ASR train 178 h, 987 speakers; TED/TEDx | CC-BY-NC 4.0 on repo page; video built by a script from source; repo archived July 2025 [read page] |
| TalkVid | 1,244 h HD/4K, 7,729 speakers, 15 languages incl. Spanish (per-language hours not found) | CC BY-NC 4.0; signed research agreement by email; clips fetched from YouTube links [read page] |
| LIP-RTVE | 13 h Spanish TV, continuous speech | licence and access not stated on the page; an extended version is in progress (IberSpeech 2024) [read page + snippet] |
| CMU-MOSEAS | 40,000 labelled sentences in es/pt/de/fr, under 20 h audio-visual per language [read page + snippet] | distribution and licence not found (GitHub 404) |
| MultiTalk (2406.14272) | 420 h, 20 languages (Spanish unconfirmed), 2D video | licence not found [abstract] |
| MTFB (2510.06612) | 95.04 h, 12 languages incl. Spanish | release status not found |
| AV@CAR | Spanish, 20 speakers, 475 sentences used | availability not found |
| VoxCeleb2 | multilingual celebrity interviews; Spanish share not found | licence not read |
| Common Voice, LRS3, Wikitongues | no video / English-only / not checked | - |

Usability [inference]: CC BY-NC is fine for a non-commercial closure/sync eval if we do not redistribute clips; TED/TV material is frontal, but 25 fps and compression limit closure detection. A consenting speaker recorded by us with a controlled script (section 5) is the better primary evidence; one of these corpora is a second check. Our use-case needs the same person's English and Spanish ideally; none of these gives that.

## 5. Split-by-phoneme closure design (proposal, not run)

**Alignment.** Spain-Spanish MFA dictionary v2.0.0 (82,355 words, CC BY 4.0) has a phone set that includes [beta], [eth], [gamma] plus b d g; acoustic model v2.0.0 trained on about 1,770 h (Common Voice 8, MLS Spanish, M-AILABS, GlobalPhone, Google i18n), CC BY 4.0; reported WER 11.5%, CER 5.7% on its own training corpus, so no alignment-error figure exists [read page]. Whether the dictionary picks [beta] vs b by context: not found; do not trust it. WhisperX supports `es` by a language-specific wav2vec2 aligner, BSD-2 licence; README calls it phoneme-level but quantitative accuracy is not given [read page]; I believe the Spanish models are character-based CTC [inference, unverified]. Plan: MFA for phone boundaries; spot-check 30 tokens per class by eye in an audio editor and report boundary error.

**Classes (fix before looking at any generated clip).**
- A: /p/ any position, closure expected (Parrell: 1.3-1.4 mm everywhere).
- B: /m/ word-initial and medial (nasal also closes lips).
- C: /b/ after pause or after nasal /m n/ (stop context; Parrell: about 1.4 mm).
- D: /b/ (spelled b or v) between vowels or after other continuants (approximant expected; about 3.4 mm).
- Excluded: /f/, /w/, geminates, tokens shorter than 2 frames in the aligned phone, tokens within 120 ms of a clip edge, word-final /m/. Report them separately, never pooled.
- Context controls: vowel context /a_a/ for the primary analysis (rounded vowels shrink the lip gap and confound it); /u_u/ as a secondary check; stressed vs unstressed as a covariate.
- Negative controls: sentences with no bilabials (/t d k s l/ and vowels): closure rate should be near zero, which also checks the threshold.

**Measure.** Per token, minimum normalised inner-lip gap over [phone start - 1 frame, phone end + 1 frame]. Closure threshold set on REAL Spanish footage (separating class-A tokens from /a/ vowel frames, Youden's J), then frozen before any generated clip is scored. Outcome per class: closure rate, and R = generated rate / real rate of the same speaker and class.

**Pre-registered rules (proposal).**
1. Metric valid only if, on real Spanish video, A and B close in at least 80% of tokens and D is at least 20 percentage points below C (replicates Parrell's direction). Otherwise stop and use human blind rating only.
2. Tokens: at least 30 per class per condition (project rule). By the rough rate above (about 0.46/s /p/, 0.54/s /m/, 0.53/s /b/ split into C and D), reaching 30 in class A or B needs about 55-65 s of speech and D likely more; budget about 6-8 min of script (about 120-150 clips of 3 s), one speaker, plus a second speaker if possible. [computed + inference]
3. Language-gap claim allowed only if Spanish R(A) and R(B) are below English R(A) and R(B) by at least 15 points with bootstrap CIs (clustered by clip) excluding 0, using the same speaker and matched English sentences. Class D is reported as descriptive only.
4. If R is about equal in both languages but raw Spanish rate is lower, record "language difference is in the speech, not the model".

**Script design.** About 40 Spanish and 40 matched English sentences, 3 s each, same speaker reading both (or same TTS voice as a secondary, since voice changes sync but not closure in our earlier tests): (i) /p/ and /m/ in /a_a/ and word-initial after a pause ("Papá", "la mapa" style pairs; real sentences), (ii) /b/ after pause or nasal ("Buenos", "un beso", "en Barcelona") for C, (iii) intervocalic /b/ ("la boda", "el abuelo") for D, (iv) b/v spelling pairs ("vaca/baca") to check the model does not use text, (v) no-bilabial controls, (vi) normal and +20% rate (Spanish natural pace is already about 26% more syllables per second). Avoid /f/ and rounded vowels beside targets in the primary set. Record 25 fps or higher (50 fps if the camera allows, to cut the 40 ms sampling problem), front view, even light.

## What I could not verify
- Any Spanish-vs-English lip rounding, jaw, or coarticulation comparison from video; Spanish /m/ closure data; percentage of closed /b/ tokens in Castilian speech (Sola 2019, Carrasco et al. 2012 not read).
- Phoneme/s and /p b m/ per second on a comparable spoken English vs Spanish basis (only a written-text Latin American count and a telephone-speech English phone list).
- Whisper-tiny layer-wise phonetic content, fast-speech behaviour, or effect of 30 s padding: search budget ran out before I searched.
- Any GitHub issue or user report on MuseTalk/LatentSync Spanish quality; any paper testing mHuBERT, XLS-R or PPG encoders in lip-sync.
- Licences for LIP-RTVE, CMU-MOSEAS, AV@CAR, MultiTalk, MTFB, VoxCeleb2 (not on pages I read); Spanish hours in TalkVid and VoxCeleb2; Wikitongues.
- Whether MFA's Spanish dictionary assigns [beta] by context; WhisperX Spanish aligner type and accuracy; exact Spanish hours in the Whisper pie chart (11,100 is read from garbled text, one secondary source says 11,000).
- Whether Parrell's EMA numbers carry over to pixel-based lip gaps at 25 fps: they do not convert directly (mm sensor distance vs pixel gap).

## Sources
Parrell 2011 https://pmc.ncbi.nlm.nih.gov/articles/PMC3703669 ; Fernandez-Lopez & Sukno https://arxiv.org/abs/1704.08035 ; Guirao & Garcia Jurado https://www.erudit.org/fr/revue/rql/1990/v19/n2/602680ar.pdf ; Pellegrino et al. https://www.gwern.net/doc/cs/algorithm/information/2011-pellegrino.pdf ; Coupe et al. https://pmc.ncbi.nlm.nih.gov/articles/PMC6984970 ; Whisper https://arxiv.org/abs/2212.04356 ; MuseTalk https://arxiv.org/abs/2410.10122 and code https://github.com/TMElyralab/MuseTalk ; LatentSync https://arxiv.org/abs/2412.09262 ; MuEx https://arxiv.org/abs/2510.06612 ; audio features https://arxiv.org/abs/2411.13209 ; PASE https://arxiv.org/abs/2504.05803 ; MuAViC https://github.com/facebookresearch/muavic ; TalkVid https://github.com/FreedomIntelligence/TalkVid ; LIP-RTVE https://aclanthology.org/2022.lrec-1.294 ; MFA models https://mfa-models.readthedocs.io ; WhisperX https://github.com/m-bain/whisperX ; Greenberg 1996 https://www.ldc.upenn.edu/sites/default/files/1996-greenberg-Insights-spoken-language.pdf.
