# F1: Source motion leakage in dubbing (jaw / chin / cheek)

Date: 2026-12-21. Read-only literature pass. Tags: [read page] = fetched and read (through a summarising fetch tool, not raw HTML), [abstract only], [snippet] = search-result text only, [inference] = my reasoning, not a source claim. "Not found" means I searched and did not find it, not that it does not exist.

## 0. Short answer

- Leakage from the source video is a named, studied problem. The strongest paper is KeySync, which measures it with a "LipLeak" metric and builds its mask to cover the jaw. [read page]
- The usual published fix is on the training or masking side: bigger or lower masks, mask-free editing, closed-lip references. The published problem is mostly that the *generator* sees leaking cues. Our situation is different: our generator is fine, but the *compositing* leaves real jaw pixels in the output. I found no paper that studies that exact case. [inference]
- Prior art does exist for "neutralise the source mouth before lip-sync": VideoReTalking (3DMM canonical expression, trained nets), Sieve's SieveSync (LivePortrait retargeting before MuseTalk, vendor blog), Wav2Lip Studio "Zero Mouth" (community tool). A landmark-driven warp or low-pass of the source jaw as a training-free fix: not found.
- No published number I found ties a sync-metric drop directly to *jaw pixels left in the frame*. The closest are mask ablations (KeySync Table 4) and a preprocessing ablation (HighSync). Details in section 3.

## 1. What papers say about source leakage

### KeySync (arXiv 2505.00497) [read page]
- Defines expression leakage as the model "inadvertently retain[ing] facial expressions from the original input". It matters most in cross-sync (audio does not match video), which is exactly dubbing.
- LipLeak metric: feed silent audio plus non-silent video, compute mouth aspect ratio (MAR) from lip landmarks, count a frame "open" if MAR > 0.25 (chosen empirically). LipLeak = share of open frames. Lower is better.
- Mask: built from landmarks, covers the lower face, extends slightly above the nose (upper cheek) and to the bottom edge of the image "to block jaw leakage". Their reasoning: cheek and jaw motion carry lip information.
- Mask ablation, cross-sync (Table 4): mouth-only mask LipScore 0.23 / LipLeak 0.38; full lower-face 0.35 / 0.28; nose-level 0.34 / 0.35; their final mask 0.48 / 0.16. Mouth-only masks leak "residual mouth movement and shading"; full lower-face masks hurt image quality (CMMD 0.743 vs 0.070).
- Reconstruction vs cross-sync LipScore (Table 1): LatentSync 0.52 vs 0.14; Diff2Lip 0.49 vs 0.16; IP_LAP 0.36 vs 0.17; KeySync 0.46 vs 0.48. The authors argue high reconstruction scores partly come from leakage.
- Cross-sync LipLeak: DiffDub 0.56, IP_LAP 0.28, Diff2Lip 0.25, TalkLip 0.66, LatentSync 0.33, KeySync 0.16. MuseTalk and Wav2Lip are not in the tables.
- Caveat: the text says the mask goes "slightly above the nose" yet the ablation says reaching the eye region matters for LipScore; the paper does not reconcile this. They do not report SyncNet offset/confidence (they say it is less effective).
- Relevance to us [inference]: the "mouth-only mask leaks" result is the closest published analogue to our tight paste. But KeySync's leak is the model inferring mouth motion from the mask/context while generating; ours is real pixels surviving the paste. Both predict the same direction: wider coverage that includes the jaw lowers leakage and raises cross-sync score. Our dose-response (7 px -1.28, 14 px -1.06, 24 px -0.80 confidence loss vs default) fits that direction but does not prove it (see section 5).

### HighSync (arXiv 2605.16918) [read page, HTML v2]
- Names two leak routes: (1) preprocessing: per-frame face crops whose bounding-box height tracks mouth opening, shifting the upper face vertically across frames; (2) weak biomechanical coupling of upper and lower face that a temporal module can exploit.
- Fixes: crop size normalised to the max bounding-box height per video; a mask blocking attention from lower-face to upper-face tokens across time; lossless PNG masks (JPEG residuals leak lip texture); one random reference shared across all 12 training frames.
- VFHQ LSE-C ablation: neither fix 3.15; normalised preprocessing only 6.12; masked attention only 5.24; both 7.02. FID/CSIM roughly unchanged.
- Silence test: closed-lip fraction 0.93 for HighSync vs 0.68-0.84 for baselines.
- Relevance [inference]: matches our own finding that MuseTalk's chin-based crop leaks mouth opening (see CLAUDE.md "Fine-tune run 1"). It also warns that anything correlated with mouth opening (crop, mask edge, JPEG residue) is a leak channel.

### MuseTalk paper (arXiv 2410.10122 v3) [read page]
- Names "the leakage of lip movement information in training data pairs". Informative Frame Sampling picks references pose-consistent (chin landmarks) but lip-inconsistent. Dynamic Margin Sampling uses random margins around the chin so the model cannot infer mouth shape from nose position; margins must be drawn independently for reference and source or "the hint remains".
- Inference blend keeps the lower face "excluding the nasal region" with Gaussian-blurred edges; no exact upper boundary given. The word "jaw" is not used.
- Official docs: `bbox_shift` (mask top edge) strongly controls mouth openness, positive = more open. [snippet]

### LatentSync (arXiv 2412.09262) [read page]
- Fixed mask covering the whole face region (constant position and shape) specifically because landmark-driven masks "provide cues about lip movements". Bigger mask without SyncNet loss gives more audio reliance (qualitative Fig. 2, no numbers). No jaw-specific discussion; no leakage analysis of reference frames.

### Others
- X-Dub (arXiv 2512.25066) [read page, first ~100k chars]: mask-boundary lip-shape leakage (varying rectangular masks let mask size carry lip motion; "shortcut learning"). Fix: 3DMM masks with jaw opening fixed at 0.4 for the generator, then a mask-free editor trained on self-bootstrapped pairs. Sync-C HDTF editor 8.562 vs LatentSync 8.163. No jaw/cheek discussion.
- OmniSync (arXiv 2505.21448) [read page]: mask-free training; says explicit masks "cannot fully prevent unwanted lip shape leakage"; timestep-dependent sampling (too low a threshold "will leak the original lip shape"); dynamic spatio-temporal CFG. No direct leakage metric; qualitative only. HDTF LSE-C: OmniSync 7.309, LatentSync 8.050, MuseTalk 6.890.
- SyncAnyone (arXiv 2512.21736) [read page]: small masks let the model infer lips from "chin contours and facial dynamics"; large masks hurt consistency. Stage 2 is mask-free, trained on pseudo-pairs.
- UniSync (arXiv 2603.03882) [read page]: "strict masking limits natural jaw motion, making speech appear stiff"; trains mask-free, uses a mouth mask only at inference with latent injection and Gaussian soft compositing. No leakage measurement.
- EdiDub (arXiv 2505.23406) [read page]: does not address source-mouth leakage directly; notes DDIM inversion starts from the original clip (which has the original lips) and does not measure this.
- Yaman et al., "Assessing Identity Leakage" (arXiv 2511.08613) [read page]: leakage here = lip shape from the identity *reference*. Proposes Silent LSE-C/D and audio-matched vs audio-mismatched gaps (LSD-CR/AR). Finding: silent-input scores alone do not show leakage; mismatched-audio testing is needed. MuseTalk and LatentSync not evaluated.
- Yaman et al. earlier (arXiv 2307.09368) [read page]: silent-lip generator makes the reference lips closed; LRS2 LSE-C 7.271 -> 7.752, LSE-D 7.106 -> 6.413 with it.
- "LipsChange": not found as a paper or method. Only an unrelated vendor tool ("WeryAI video-lips-change") turned up [snippet]. I cannot tell what the requester meant.

## 2. Cheap, training-free ways to neutralise source jaw/cheek motion

| Idea | In prior work? | Evidence |
|---|---|---|
| Wider mask that includes jaw/cheeks (soft edge) | Yes (KeySync mask to image bottom; LatentSync fixed full mask; Wav2Lip Studio "dilate the mouth mask ... hides the original mouth") | [read page] |
| Canonical / neutral expression video before lip-sync | Yes, trained: VideoReTalking re-renders every frame with a neutral 3DMM template expression via a reenactment network, then synthesises the lower half; default template "neutral" in the repo [snippet via search] | Paper has no leakage number I could read |
| Close the source mouth with a pre-pass | Yes: SieveSync uses LivePortrait retargeting to "neutralize unintended lip movements" before MuseTalk [snippet; vendor blog, not independently benchmarked; I could not open the page]. LivePortrait has a lip-retargeting module and a target lip-open ratio, 0 = closed [snippet, community mirror]. Wav2Lip Studio "Zero Mouth": two passes, "sometimes little effect" and "can add flickering" [read page] | No numbers |
| Closed-lip reference | Yes (silent-lip generator, 2307.09368) but it is about the *reference* input, not the pasted source frame | [read page] |
| Landmark-driven warp (TPS / affine / flow) of the source lower face toward a still reference | Not found. A TPS-based dubbing paper (arXiv 2309.00030) exists but its snippet does not describe suppressing source mouth motion [snippet] | Probably novel as a *compositing-side* fix for generator-plus-paste pipelines; I cannot rule out unpublished or blog use |
| Temporal low-pass or damping of jaw landmark trajectories (keep head pose, remove articulation) | Not found | [inference] Speech articulation sits at syllable rate (roughly 3-8 Hz, general knowledge); head/pose drift is slower, so a cutoff near 1-2 Hz might separate them. Unverified |
| "Listening" / closed-mouth source clip | Partly: HeyGen LiveAvatar asks for a silent listening segment of ~15 s [snippet]. But Sync's lipsync-2 and lipsync-2-pro *require* natural speaking motion in the source, and only sync-3 "can animate closed lips" [read page]. So products moved to generators that do not need source speech motion, not to silent sources | |
| Retiming source (slow-down, frame-hold at mouth peaks) | Not found for leakage | [inference] |
| Ping-pong loops | Not found as a leakage fix. Our RESEARCH_RULES ban looped footage as evidence anyway | |
| Blending generated lower face at low weight | Equivalent to soft mask; Wav2Lip Studio notes blur larger than dilate lets the original mouth show through [read page] | |

Take-away [inference]: the novel part is not "neutralise the source", which exists, but doing it *without a new network* and *only to the jaw/cheek band outside the generated mouth patch*, with a measured dose-response.

## 3. Published measurements linking sync-metric drops to leakage

- KeySync Table 4 and Table 1 (numbers in section 1): mask size changes both LipLeak and cross-sync LipScore in the same direction. This is a mask-size dose-response in a trained model, the closest match to our mask-width sweep. [read page]
- HighSync: removing leak routes moves LSE-C from 3.15 to 7.02. [read page] Shows leak channels can dominate the score, but it is about training, not compositing.
- Yaman 2511.08613: standard audio-matched scoring can overstate sync; the matched-vs-mismatched gap is the leakage signal. [read page]
- KeySync and 2511.08613 both argue reconstruction scores are inflated by leakage. Nobody I found measured the *opposite*: what a stray real jaw does to a SyncNet confidence on mismatched audio in a *composited* result.
- Not found: any paper using the SyncNet confidence drop of pasted-patch methods (tight paste) vs full lower-face methods as a leakage measure. [not found]

## 4. Source-clip recording advice from commercial tools

Note: these are for building *avatars* (training the clone), not for dubbing existing footage. Different goal.

- HeyGen Instant Avatar [read page]: one uninterrupted take, at least 2 min, no cuts; look at camera; calm posture; head turn at most 30 degrees; hands below chest; "Keep your lips closed during pauses at natural rest"; 2-3 s pause at start, 1-2 s between longer sentences; 1080p or 4K60; tripod. Digital-twin guide [read page]: keep face large in frame ("A face that's small in the frame gives softer lips and teeth"), hands away from face, expressive.
- HeyGen video translation [snippet]: front-facing within ~45 degrees, little or no occlusion for Speed mode; Precision mode for side profile or occlusions; large head movement, fast cuts and small faces hurt sync.
- Synthesia personal avatar [read page]: close your mouth when you breathe or pause; short pauses every 2-3 sentences, 3-5 s between topics; camera still; do not cover face; one person in foreground; 1-5 min continuous take.
- Sync Labs [read page]: front-facing, mouth and lower face clear of hands, microphones, hair; even lighting; tripod; one face (or speaker selection); 1080p recommended; "natural speaking motion" needed for lipsync-2 / 2-pro; model "learn[s] to mimic the speaking style in the input video" [snippet]. Nothing on pauses.
- Pattern [inference]: closed lips in pauses and still camera are asked for training clips. Nobody asks dubbing users to keep the jaw still. For a dubbing source, the practical equivalent would be long pauses with closed lips, but then the source is not a talking clip.
- I did not find Synthesia's "personal avatar from video" guideline page content in full, only the page above.

## 5. Caveats on our own hypothesis [inference]

The dose-response (wider mask, smaller loss) is also what you would expect from non-leakage causes: (a) mask seam or blur patterns that SyncNet reads; (b) more generated pixels in SyncNet's lower-face crop; (c) the tight patch simply being smaller and blurrier. Only experiments that vary source jaw motion while holding the paste fixed can separate these. Also the owner prefers tight paste by eye, so a SyncNet drop may not be a perceptual loss; a mismatched-audio human test is needed.

## 6. Ranked experiments (one laptop, pre-register pass rules, >= 30 items per condition per RESEARCH_RULES)

1. Free re-analysis of existing 36 pairs: per-sentence SyncNet confidence drop (tight minus default) vs source jaw-motion energy (variance of chin/jaw landmark velocity in the source clip over that sentence's frames, source-audio-independent). Pass: Spearman rho >= 0.4 (p < 0.01) at 7 px, and the slope shrinks at 24 px. Fail: rho < 0.2 means leakage is not the driver. No GPU.
2. Matched-audio control: run the tight and default pastes with the source clip's *own* audio (reconstruction), same sentences. Also run silent audio and compute KeySync-style LipLeak (MAR > 0.25) on the *composite*. Pass for the hypothesis: tight-vs-default penalty falls below 0.3 in matched audio while >= 1.0 in mismatched audio. If the penalty stays ~1.3 in matched audio it is a seam/blur effect, not leakage.
3. Directional mask widening: at fixed 14 px, widen downward only (jaw band) vs sideways only (cheek band) vs symmetric. Pass: downward-only recovers at least 0.3 more confidence than sideways-only (paired, 36 items), plus no visible seam in a blind check. Cheap, existing batch script.
4. Source with naturally still jaw: choose source windows where the speaker was in a real pause or listening (real footage, not looped). Pass: tight-paste penalty on those windows is <= 25% of the penalty on speaking windows. Needs only existing or newly recorded real footage.
5. Training-free jaw damping: temporal low-pass (cutoff 1.5 Hz, also test 3 Hz) on lower-face landmark trajectories, then TPS-warp the jaw/cheek band outside the generated patch toward the smoothed trajectory, feathered, with strength 0.5 and 1.0. Pass: recovers >= 50% of the gap at 7 px AND a blind human pair test (>= 30 items, wrong-audio and dubbed) does not prefer the undamped version, with no rubber-face/chin-distortion reports. Risk: frozen-jaw uncanny look. Direct novelty target.
6. Pre-pass mouth closing via LivePortrait lip retargeting (SieveSync idea) then tight paste. Pass: composite LipLeak and SyncNet confidence both better than baseline without identity/blur loss. Last because it needs installing and downloading weights (not allowed in this pass; owner must approve) and has an identity and sharpness risk (Wav2Lip Studio warns of flicker with its equivalent).

## 7. What I could not verify

- "LipsChange": no paper or method found. I do not know what it refers to.
- The SieveSync claim comes from a search-result summary; the blog URL returned 404 on the redirect and I did not read the page itself. No independent benchmark found.
- LivePortrait closed-lip ratio setting comes from a community mirror of the repo [snippet], not the official README.
- VideoReTalking details are from search snippets and the repo README, not the method section.
- I read pages through a summarising fetch tool, so exact table values may carry transcription errors; X-Dub was read only up to ~100k of 119k characters. Please spot-check any number before it goes into docs/RESEARCH_REPORT.md.
- I found no published SyncNet-confidence measurement of "real jaw left in frame" on composited dubbing; absence may reflect my search, not the literature.
- Flawless AI refinement PDF (jaw-open controls) returned 404; only a search snippet says negative Jaw-Open overrides close lips on M/B/P. Not used above.
- Synthesia's full video-guidelines page for personal avatars from pre-recorded footage was not read.
- HeyGen's exact statement on pauses for translation: not found.
- The 3-8 Hz syllable-rate figure is general knowledge, not sourced here.
