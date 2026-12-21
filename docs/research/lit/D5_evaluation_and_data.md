# D5 - Evaluation and data (literature scan, 2026-12-21)

Tags: [read page] = I fetched the page text; [abstract only] = only the abstract/summary seen; [search snippet] = from a web search result, not opened; [inference] = my reasoning; "not found" = looked, nothing. Nothing was downloaded.

## 1. Data: free talking-face sources and what each licence forbids

| Set | What it is | Licence / access (as read) | Fit for us |
|---|---|---|---|
| HDTF | ~16 h, 720p-1080p YouTube talks, 300+ subjects, English (language not stated) [search snippet]; clips cropped to 512x512 [read page] | README says CC BY 4.0; repo sidebar says GPL-3.0 (unclear which covers what) [read page]. Ships YouTube URLs + timestamps + crop files, you download and cut yourself [read page]. Video copyright stays with uploaders [inference] | Best easy source of 4+ English faces. Small (low tens of GB at most [inference]). |
| TalkVid-Bench (500 x 5 s clips) | Held-out test slice of TalkVid, balanced over language (15, incl. Spanish), ethnicity (Black/White/Asian), gender, age 0-60+ [read page] | HF card: CC BY-NC 4.0; mp4 + m4a are in the repo and each row has a YouTube link and ethnicity/age/gender/language fields [read page]. Full TalkVid (1,244 h, 7,729 speakers) is distributed as URLs+timestamps to verified researchers under a stricter licence [read page, paper] | **Best match for "diverse faces incl. Spanish".** Non-commercial; no redistribution implied. Size not stated; 500 short clips is probably a few GB [inference]. Only ~5 s clips, Spanish count not stated. |
| Hallo3 training data | 70+ h talking-head + wild clips, 46 GB .tgz [read page] | **CC BY-NC-ND 4.0**: non-commercial, no derivative works [read page]. Generating dubbed outputs from it may count as derivatives; do not publish outputs [inference] | Possible but legally the most awkward. Skip unless needed. |
| CelebV-HQ / CelebV-Text | 35,666 clips (CelebV-HQ); 70,000 clips, ~279 h (CelebV-Text) [read page] | "Non-commercial research only"; no copying/publishing/distributing beyond one site [read page]. URLs + download script (youtube_dl) [read page]. Languages not stated | Diverse faces but unknown language mix; restrictive. Low priority. |
| MEAD | 60 actors, 8 emotions, 7 views, studio [search snippet] | Code MIT; data under a separate "Terms of Use" PDF [read page]; a mirror says non-commercial [search snippet]. Part0 = 48 actors released; Part1 status unknown [search snippet]. Baidu/Google Drive [search snippet] | Controlled, English; emotional speech, not our use case. |
| RAVDESS | 24 actors (12F/12M), North American English, 720p, ~500 MB per actor speech zip [read page] | CC BY-NC-SA 4.0 (commercial licence purchasable) [read page] | Tiny, clean, gives 24 more faces; SA means outputs derived may need SA. Emotional-acted lines. |
| VoxCeleb2 | 5,994+118 speakers, 145k videos [read page] | Metadata CC BY-SA 4.0; **audio/video files "no longer available" from the official site** [read page]. A secondary source says academic-only [search snippet]. Conflicting licence statements elsewhere | Not realistically obtainable now. Drop. |
| AVSpeech | ~4,700 h, 290k YouTube videos, 3-10 s single-speaker clips, "many languages" [read page] | Licence not stated on page; a paper claims CC BY 4.0 (unverified) [search snippet] | URL list only; heavy scraping; skip. |
| LRS3-TED | English TED | CC BY-NC-ND 4.0 plus TED terms (KAIST page contradicts itself) [search snippet] | English only; skip. |
| MuAViC | 1,200 h, 9 languages, TED/TEDx; Spanish AV-ASR 178 h, 987 speakers [read page] | CC-BY-NC 4.0 [read page]; repo gives scripts to build media from TED, not files [read page] | Only real multi-speaker **Spanish** AV set with a clear path. Fetch a handful of talks, not 178 h. |
| LIP-RTVE | ~13 h Spanish TV news [search snippet] | Requires an NDA with RTVE first [search snippet] | Not free-open. |
| CMU-MOSEAS | Spanish/Portuguese/German/French YouTube, 40k labelled sentences [abstract only] | Licence/download not found | Maybe; check later. |
| NeRSemble | 222 subjects, 16 cams, 203 TB total [search snippet] | Request form, terms not read | Far too big; skip. |
| THEval real set | 5,011 videos, 31 YouTube channels, 18 h, Spanish/Italian/English/French/Japanese/Chinese [read page] | "Coming soon", no licence stated [read page] | Watch for release: ideal Spanish test material. |
| Wikitongues | Short interviews; Spanish page lists 60 videos [search snippet] | Licence per video: mostly CC BY-SA 4.0, some CC BY-NC 4.0 [search snippet]; mirrored on Wikimedia Commons [search snippet] | **Cleanest redistributable Spanish speakers** (CC BY-SA lets you show results publicly with attribution + share-alike). Quality varies (webcam, off-axis, background). |
| Pexels / Pixabay | Stock clips | Pexels licence page silent on AI [read page], but its help centre says scraping/ML collection and API-built datasets need permission [search snippet]. Pixabay summary silent on AI; bans standalone redistribution and "immoral/illegal" use of recognisable people [read page] | Fine for a few hand-picked clips shown to the user; not for a published benchmark. |
| Spanish audio only (to drive dubbing) | Common Voice Spanish: CC0, ~593 h validated (v25) [search snippet]; MLS Spanish: CC-BY (version/hours not confirmed) [search snippet] | Safe to redistribute | Use for driving audio so audio licensing is never an issue. |

**Meaning of the licences** [inference from the terms above]: NC = no commercial use (a paid real-estate product is out; a research paper is fine). ND = you may not publish modified versions (dubbed outputs are modifications). SA = derived material must carry the same licence. "Internal use at one site" (CelebV) = do not re-host clips. Never publish rendered clips of third-party faces from NC/ND sets; publish metrics and clip IDs instead.

**Disk**: 186 GB is plenty; HDTF subset + TalkVid-Bench + 24 RAVDESS speech zips + a few Wikitongues/TED talks is well under 30 GB [inference].

**Proposed face set (>=4, mixed)**: TalkVid-Bench rows chosen by metadata (e.g. 2 F + 2 M, one older, one dark-skinned, one with glasses/beard if the metadata or a quick look supports it, at least 2 Spanish speakers) + the CC BY-SA presenter we already have + 2-3 Wikitongues Spanish speakers. Beard/glasses are not metadata fields; select by eye [inference].

## 2. Metrics

| Metric | What it does | Weaknesses / evidence | Local cost |
|---|---|---|---|
| LSE-C / LSE-D (SyncNet) | Confidence / distance from a 2017-era sync net | 2AFC vs humans: LSE-D 0.28, LSE-C 0.23 (0.5 = chance), LSE-O 0.58; 15 raters, 4 methods, 10 videos [read page, 2403.06421]. THEval Spearman with humans: LSE-C -0.16, LSE-D -0.27 [read page]. VoiceCraft-Dub: r=0.36 LSE-D vs humans [search snippet]. Sensitive to face margin/translation [search snippet, 2405.04327] | Already running |
| LMD on mouth | Landmark distance, needs real reference | Best 2AFC for lip-sync, 0.756 [read page, 2403.06421] | Free (MediaPipe) |
| SparseSync / Synchformer | Newer sync model | 2AFC 0.678 [read page]; weights licence not found [search snippet] | Checkpoint size not found |
| AV-HuBERT AVSu/AVSm/AVSv | Cosine sim on AV-HuBERT features (unsupervised sync; vs-GT sync; visual-only) | More stable than SyncNet on GT pairs; no correlation number, 10 raters [read page, 2405.04327]. Code/weights not found | Moderate (AV-HuBERT-base, several hundred MB [inference]) |
| PVSync (2610.09223) | Timing + viseme articulation; 143M-param trained backbone | Spearman 0.83 with 180-rater rankings of 13 models vs 0.34 LSE-C; chunk ROC-AUC 0.836 (worst-phoneme) vs 0.705 LSE-C; trained on VoxCeleb2+others, **languages not stated** [read page]. **Code/data "after acceptance" - not released** | Not usable yet |
| THEval (2511.04520) | 8 metrics. Mouth Quality = MUSIQ on landmark mouth crop; Lip Dynamics; Silent Lip Stability (mouth-opening MAD on >=300 ms silence); Lip-Sync = |mouth openness - audio RMS| on speech frames [read page] | Spearman with humans: Final 0.870 (CI 0.65-0.97, n=17 models); Mouth Quality 0.765; Head motion 0.763; Lip-Sync 0.404; Silent stability 0.484; FID 0.21; FVD 0.29; LMD-F 0.23 [read page]. 3,519 ratings, alpha 0.74 [read page]. Code: github.com/Newbyl/THEval [read page] | MUSIQ/TOPIQ/FaceXFormer/Silero VAD; weights sizes not stated |
| HighSync "SILENT" score (2605.16918) | Fraction of closed-lip frames when fed 5 s of silence | HighSync 0.93 vs 0.68-0.84; **how "closed" is judged is not described**; no leakage score formally defined [read page]. Same idea as our silent-audio leak test | Free |
| Silent LSE / LSD (2511.08613) | Silent-input LSE and audio-matched vs mismatched LSE gap = lip leakage; names SI/AM/XM test setups [read page] | No human correlation; code not found | Free (reuse our SyncNet) |
| NR-IQA on mouth crop (HyperIQA, MUSIQ, TOPIQ, CLIPIQA) | Sharpness-ish quality | 2AFC: UNIQUE 0.785, LIQE 0.726 best; MUSIQ, DBCNN, CPBD also tested [read page, 2403.06421]. pyiqa has HyperIQA etc.; weights on HF; weight sizes not stated; **PolyForm Noncommercial licence** [read page] | pip + small downloads; fine for research |
| FID / FVD | Distribution distances | FID 0.21 / FVD 0.29 with humans [read page, THEval]. FVD barely reacts to large temporal corruption, can be gamed by static video [abstract only, 2404.12391] | Pointless at n < several hundred [inference] |
| CMMD (CLIP + MMD) | Replaces FID; "works from smaller samples" per paper [search snippet] | Still a distribution metric; needs CLIP weights (size not found) | Possible, low value for paired dubbing |
| LPIPS / DISTS | Full-reference vs the real frame | Only meaningful when a reference exists (e.g. re-dub the original audio) [inference]; correlation numbers not found | Small |
| VBench-style temporal (flicker, smoothness, subject consistency) | Not re-read this session [inference from memory] | Not checked for talking heads | Skip |
| Our own: closure event rate, Laplacian detail ratios, contour jerk | Built | Note THEval's Mouth Quality (MUSIQ on mouth) is a published cousin of our mouth-detail ratio, and "Silent Lip Stability" a cousin of our silent-audio leak test; both cited correlations beat LSE | Free |

Take-away [inference]: published evidence says **no-reference mouth-region quality and mouth-landmark geometry track humans better than SyncNet confidence**. THEval's per-metric correlations are across 17 *models*, not clips, so they say little about ranking two of our variants on one face.

## 3. Human evaluation with few raters

- **Format**: for "which variant is better" use blind forced-choice A/B (with a tie or "can't tell" option); it needs far fewer rater-minutes than MOS and avoids rater scale drift. Use MOS only for absolute anchors. Pairwise analysis guide + free Matlab code (pwcmp) incl. outlier analysis, CIs, and a prior for few observers: Perez-Ortiz & Mantiuk [abstract only, 1712.03686].
- **Scaling**: Bradley-Terry is the standard conversion of pairwise votes to scores; Chatbot Arena bootstraps it, and says bootstrap and sandwich intervals were nearly the same [search snippet, 2403.04132]. A video paper resamples votes 1000 times [search snippet]. A colour-video benchmark used >=10 raters per pair, 22 pairs per rater [search snippet].
- **Rater counts in comparable papers**: 15 raters (2403.06421), 10 raters (2405.04327, HighSync 50 clips x 10 raters), 180 + 96 Prolific raters (PVSync), 2-5 annotators (TalkVid filter validation, kappa 0.79) [all read page]. Standards: BT.500 recommends >=15 subjects, P.913 >=24 [search snippet]. So 5-10 raters is below usual practice; say so in the paper.
- **n needed (binomial, 80% power, 5% two-sided, independent trials)** [inference; my arithmetic]: true win-rate 0.75 -> ~29 trials; 0.70 -> ~47; 0.65 -> ~85; 0.60 -> ~195. Votes from the same sentence/rater are correlated, so effective n is smaller: budget ~1.5-2x. Our rule ">=30 items" detects only strong preferences (>=0.75).
- **Resample items AND raters** [inference]: two-level (cluster) bootstrap: resample sentences, then raters within them. With 5 raters the rater level gives wide intervals; report per-rater win-rates next to the pooled one and treat consistent direction across all raters as the evidence. Agreement: Krippendorff alpha (THEval: 0.74) or Fleiss kappa per pair [read page for alpha].
- **Bias controls** [inference]: randomise A/B side per trial and per rater; randomise trial order; include **A-vs-A null pairs** (expect ~50%, measures side bias), **repeated pairs** (test-retest consistency), and **anchor pairs** (real vs obviously blurred) to drop inattentive raters; same audio, same crop, same codec/bitrate for both arms; loop or replay allowed but cap viewing; no feedback.
- **Hosting free**: THEval hosted its rating tool as a Hugging Face Space [read page]. jsPsych is MIT-licensed and can present video stimuli [read page]; hosting terms not verified. webMUSHRA does audio (MUSHRA, AB), not video, needs PHP/Python server, Chrome only, non-standard licence [read page]. Cheapest for 5 volunteers: static HTML page + videos zipped, results returned as a CSV by the rater [inference]. Not verified: free tier limits of any host.

## 4. Validating a metric against the eye with small data [inference, anchored on 2403.06421 and PVSync methods]

1. Build **pairs** of our own variants (we already have many) and get your own + volunteers' A/B votes.
2. For every pair compute metric difference; score the metric as **2AFC accuracy** = fraction of pairs where the metric picks the human-preferred clip (the measure used in 2403.06421, chance 0.5) and, when votes are graded, Spearman/Kendall on the BT scores.
3. Bootstrap over pairs for the CI; with ~60 pairs, an accuracy must exceed ~0.68 to be distinguishable from 0.5 [inference: binomial].
4. Report accuracy separately for "obviously different" and "close" pairs; metrics usually fail on the close ones.
5. Add **synthetic degradations of known size** (offset by 2/4/8 frames, mouth blur, silent audio, wrong audio) as a sanity gauge: a useful metric must be monotonic on these before it is trusted on real variants (the approach in KeyFace's LipScore appendix [search snippet]).
6. Never tune a metric threshold on the same pairs used to report its accuracy.

## Ranked experiment list (max 8)

1. **Face/language set** from TalkVid-Bench + Wikitongues + HDTF (>=4 faces, >=2 Spanish) with licence table committed; run current best pipeline vs MuseTalk baseline on 30+ sentences per face.
2. **Metric-vs-eye 2AFC study** on existing pairs (step 4 above); decides which numbers we may quote.
3. **Add THEval-style Mouth Quality (MUSIQ/TOPIQ on mouth crop) and Silent Lip Stability** to the harness; compare with our Laplacian ratio and closure rate.
4. **Silent / mismatched-audio leak battery** (SI, AM, XM from 2511.08613) per face; our tight-paste vs lower-face paste.
5. **AV-HuBERT AVS metrics** if weights are public (check repo first); test whether they rank our variants like the eye does.
6. **Position-bias and null-pair calibration** on the owner alone (A-vs-A, repeats) before recruiting volunteers.
7. **Synthetic-degradation ladder** (offset, blur, silence) as a unit test for every metric.
8. **PVSync / THEval real set re-check** later: add them if code/data appear (both "coming soon" at time of reading).

## Minimum viable evaluation package (about one day)

- `faces.csv`: id, source, licence, sex, age band, skin tone (self-labelled), beard/glasses, language.
- 30 fixed EN + 30 fixed ES sentences from Common Voice / own TTS, same audio for all arms.
- `metrics.py` outputs per clip: LSE-C/D/O, closure rate, silent-audio closure (HighSync-style), mouth MUSIQ/HyperIQA via pyiqa, Laplacian ratios, jerk.
- `battery.py`: synthetic degradation ladder + silent/mismatched audio.
- `make_ab.py`: builds randomised A/B pairs incl. A-vs-A, repeats, anchors; one HTML page with a CSV download.
- `analyse.py`: per-rater win-rates, BT scores, two-level bootstrap CIs (sentences x raters), metric-vs-human 2AFC accuracy.
- Pre-registration file written before looking at votes, as in RESEARCH_RULES.md.

Not found / open: PVSync code and weights; THEval real dataset; AV-HuBERT metric code; weight sizes for pyiqa models, Synchformer, CLIP (CMMD); TalkVid-Bench total GB and Spanish clip count; MEAD terms text; Pexels full ToS clause; P.910 clause on observers (used secondary source).
