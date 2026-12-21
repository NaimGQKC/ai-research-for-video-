# G1 - What does SyncNet actually see, and what could drive our LSE-C numbers?

2026-12-21. Read-only research; no scoring or GPU runs. Tags: [read page] = I opened the file or page (web pages came through a summarising fetch tool, so wording is not verbatim; the local code and the SyncNet paper text I read directly), [abstract only], [snippet], [inference]. The web search budget was already used up, so sources are direct fetches of known pages. "Not found" means not found in what I opened.

## Headlines

1. The network sees a 224x224 **colour crop of the whole face plus neck**, not a mouth crop. Nothing is masked. [read page: local code]
2. **Finding (b) is confounded.** `--freeze` also freezes the MuseTalk input latent, so the generated mouths differ too, not only the head motion (`harness/product/tight_batch.py` lines 76-77). [read page]
3. Splitting saved scores: the official-vs-tight gap has a **constant part of about 0.5 that does not depend on margin or motion**, plus a part that does. (Post-hoc, section 2.)
4. I found no controlled study saying a still head inflates LSE-C, and no accepted test for it. A wrong-audio control alone would probably not detect it. [inference]

## 1. What exactly the scorer sees

Code: `C:\Users\anaim\ai-video-work\syncnet_python` (the copy our runs call via `harness/eval/score_sync.py`). All [read page].

**Crop (`run_pipeline.py`)**
- l.267: the input is re-encoded to 25 fps AVI (`-qscale:v 2 -r 25 -async 1`); l.272-281 dump JPEGs and 16 kHz mono audio.
- l.202: S3FD face detector, `conf_th=0.9, scales=[opt.facedet_scale]`, default 0.25 (l.28). On our 640 px clips it therefore detects on a ~160 px wide image [inference], so box steps are coarse.
- l.69, l.80: boxes are chained if IoU > 0.5. `score_sync.py` passes `--min_track 50 --min_face_size 60`.
- l.124-131: half-size `bs = max(h,w)/2`; size and centre are median-filtered over 13 frames.
- l.146: `frame[int(my-bs):int(my+bs*(1+2*cs)), int(mx-bs*(1+cs)):int(mx+bs*(1+cs))]`, `cs=0.40`; l.148 resizes to (224,224). So the crop is 2.8bs square, with the face box in the upper ~71% and neck or collar below. The mouth is near the middle and perhaps ~30% of the width [inference from geometry; no crop inspected].
- The crop follows the face, so **slow head motion is largely removed; jitter, rotation, nodding and jaw-driven box changes are not** [inference].
- The box is re-detected on every scored clip, so two paste methods can get slightly different crops [inference].

**Network and scoring (`SyncNetInstance.py`, `SyncNetModel.py`, `run_syncnet.py`)**
- l.60-61: the crop AVI is dumped to JPEG again **with no `-qscale`**. ffmpeg's default JPEG quality is low, so fine mouth texture may be badly degraded before the network sees it. [inference; easy to verify]
- l.93: `python_speech_features.mfcc` defaults (13 coefficients, 10 ms step).
- l.119, l.124: each sample is **5 frames (200 ms)** of full 224x224 BGR, values 0-255, against 20 MFCC steps. `SyncNetModel.py` l.59: the first layer is `Conv3d(kernel=(5,7,7))` with no time padding, so all motion information is mixed in layer one.
- l.21-33: for every video window, distance to audio windows at shifts -15..+15 (`--vshift 15`, `run_syncnet.py` l.16). **Audio is padded with zero vectors** (l.25), so edge shifts compare video against zeros. With 75 frames (70 windows), up to 15/70 = 21% of comparisons at the extreme shift are such dummies [inference]. This affects the median on 3 s clips.
- l.139-144: `mdist` = mean over windows per shift. **LSE-D = min(mdist). LSE-C = median(mdist) - min(mdist). offset = vshift - argmin.**
- Sign [inference from l.29-31, l.143]: offset +1 means video window i best matches audio window i-1, i.e. the mouth is 40 ms late; +2 = 80 ms late. Our 5 real-speaker files read 0 (`results/real_speakers_syncnet.csv`). The pipeline's AVI step probably re-encodes audio as MP3, which can add encoder delay; I have not checked it.

**Paper versus released code.** The 2016 paper says the visual input is grayscale **mouth regions**, 111x111x5, searched over about ±1 s, confidence = median minus minimum, with an example value around 6 to 7 and near zero for a non-speaker [read page, [paper](https://www.robots.ox.ac.uk/~vgg/publications/2016/Chung16a/chung16a.pdf)]. The released code feeds the whole face. A user asked the repo why; the only reply is another user's "It seems to be full face", with no author explanation [read page, [issue 45](https://github.com/joonson/syncnet_python/issues/45)]. Licence: MIT [read page, [repo](https://github.com/joonson/syncnet_python)].

LSE-D / LSE-C as named metrics come from Wav2Lip, using this public SyncNet [read page, [ar5iv](https://ar5iv.labs.arxiv.org/html/2008.10010)].

## 2. A new split of our own saved scores (post-hoc, exploratory)

Since LSE-C = median - min, then `plateau = LSE-D + LSE-C` is the median distance (roughly, distance to mis-timed audio). Means over `results/round3/p13_sync_*.csv` and `p16_sync_*.csv`:

| set | arm | n | LSE-D (trough) | plateau | LSE-C | offset |
|---|---|---|---|---|---|---|
| P13 driver | official | 36 | 8.60 | 13.95 | 5.35 | 1.00 |
| P13 driver | m7 | 36 | 9.38 | 13.45 | 4.07 | 1.06 |
| P13 driver | m14 | 36 | 9.14 | 13.43 | 4.29 | 1.03 |
| P13 driver | m24 | 36 | 8.89 | 13.44 | 4.55 | 1.00 |
| P16 natural, 4 windows | official | 40 | 8.88 | 13.92 | 5.04 | 0.98 |
| P16 natural, 4 windows | m7 | 40 | 9.54 | 13.46 | 3.92 | 0.95 |
| P16 frozen | official | 10 | 8.11 | 14.14 | 6.03 | 1.80 |
| P16 frozen | m7 | 10 | 8.41 | 13.66 | 5.25 | 1.80 |

(P13 stock shows the same, but reuses the footage.)

- **The margin sweep moves only the trough.** The plateau stays at 13.43-13.45 for every tight margin.
- **Official minus tight plateau is ~0.5 everywhere** (P13 0.50, P16 natural 0.46, frozen 0.48). That is about 40% of the natural gap and 60% of the frozen gap.
- **The still frame mostly deepens the trough** (-0.77 official, -1.13 m7) and raises the plateau only ~0.2. So (b) is mainly a better best-shift match, not just more contrast.
- **Finding (c) is the trough gap shrinking** (0.66 to 0.30); the plateau gap did not move.

What the constant 0.5 is remains open [inference]: official-only jaw/chin motion that follows the new audio; a change in embedding size or texture from the large regenerated area; or a crop difference. Tests E1, E3 and E4 separate these.

## 3. What is known about SyncNet sensitivity

| factor | evidence | strength |
|---|---|---|
| Translation | "not being properly shift invariant"; horizontal-shift plots on real LRS2 video [read page, [2405.04327](https://arxiv.org/html/2405.04327)]; similar in [2307.09368](https://arxiv.org/html/2307.09368) | figures only, no numbers in text |
| Rotation / affine | same two papers | figures only |
| Crop margin | gives "inconsistent LSE-C & D scores" (2405.04327) | no numbers |
| Audio codec | on all of HDTF, mp4a vs mpga changed LSE by 0.4 on average, up to 1.2; H.264 vs H.265 "similar", no figure; humans saw no difference [read page, [THEval](https://arxiv.org/html/2511.04520) App. B] | measured |
| Image quality, brightness, head pose | listed by THEval citing the two Yaman papers; not tested by THEval | weak |
| Silence | silent stretches let any mouth shape match [read page, [2409.00971](https://arxiv.org/html/2409.00971), about their own sync net] | argument |
| Window reliability | per-window offset error std 6.35 frames; offset within 1 frame on 80% of clips at 12-frame context; Spearman with human model ranking 0.34 [read page, [PVSync](https://arxiv.org/html/2610.09223)] | measured, their setup |
| Human agreement | THEval: Spearman LSE-C -0.16, LSE-D -0.27 across models (CIs span zero). [2403.06421](https://arxiv.org/html/2403.06421): 2AFC agreement LSE-C 0.23, LSE-D 0.28 (0.5 = chance), mouth landmark distance 0.76 [read page] | measured |
| Blur / sharpness | **not found** | - |
| Seams / compositing | **not found** | - |
| Resolution ladder | **not found** | - |
| Jaw/chin motion isolated | **not found** | - |

For us, 0.4 is a third to a half of our paste gaps; paired arms with identical audio are safer than absolute values.

## 4. Is a static head known to inflate LSE-C?

- **No controlled measurement found.**
- Indirect: in SadTalker's HDTF table the lip-only Wav2Lip* gets LSE-C 10.22 while real video gets 8.21, and the authors say these metrics can reward unnatural lip motion [read page, [SadTalker](https://ar5iv.labs.arxiv.org/html/2211.12194)]. That Wav2Lip* ran on a still face is my reading [inference], and Wav2Lip was trained against a SyncNet-style judge, so this cannot isolate stillness. THEval also reports generators beating real video [read page].
- **Wrong or silent audio** is an established control, but for **lip leakage**: silent-input, matched and mismatched setups [read page, [2511.08613](https://arxiv.org/html/2511.08613)]; KeySync's LipLeak uses silent audio and counts mouth opening [read page, [KeySync](https://arxiv.org/html/2505.00497)]. I found nothing that uses it to detect static-head inflation.
- It probably would not [inference]: with mismatched audio there is no trough, so LSE-C is near floor whether the head moves or not. A still head could still boost the trough when audio does match. **Shifted audio** moves the offset and barely changes LSE-C (our journal note), so it tests timing only.
- Practical rule [inference]: compare arms only on identical source motion, and always report an untouched real clip of the same footage.

## 5. Other metrics

LSE-C/D already search over time shifts; **spatial** shift is the weak point.

| metric | what it needs | licence | 8 GB laptop |
|---|---|---|---|
| Mouth landmark distance (LMD) | ground-truth video of the same speech, so matched-audio tests only | MediaPipe (licence not re-checked) | yes; already installed |
| Mouth-opening vs loudness, silent-lip stability | landmarks + audio. THEval human Spearman 0.40 (CI includes 0) and 0.48 [read page] | own code | yes |
| [Auto-AVSR](https://github.com/mpc001/auto_avsr) visual-only lip reading (word error rate) | English; 20.3% WER on LRS3, 250M parameters [read page] | code Apache 2.0; weights may carry dataset terms | should fit (~1 GB weights) [inference] |
| [Spanish lip reading](https://github.com/mpc001/Visual_Speech_Recognition_for_Multiple_Languages) | 44.5% WER on CMU-MOSEAS, 186 MB model plus language model [read page] | non-commercial, comparison/benchmarking only | should fit [inference] |
| AV-HuBERT AVSu / AVSm / AVSv | feature cosine similarity; AVSu needs no ground truth (2405.04327) | [AV-HuBERT](https://github.com/facebookresearch/av_hubert/blob/main/LICENSE): non-commercial research [read page]; metric code not found | likely [inference] |
| [VocaLiST](https://github.com/vskadandale/vocalist) | second sync judge, 96x96 face crops, trained on LRS2 | CC-BY-NC [read page] | likely; weight size not stated |
| [Synchformer](https://github.com/v-iashin/Synchformer) | general audio-visual; offset steps look like ~0.2 s [inference], too coarse for 1 frame | MIT [read page] | not sized |
| PVSync | viseme error rate; Spearman 0.83 vs humans | code "upon acceptance" | not available |

Lip-reading error on 3 s clips will be noisy [inference]: pool over sentences, score real clips as the ceiling, and treat it as unvalidated (rule 9).

## 6. Five control experiments (syncnet_python + cv2/numpy, existing clips)

**Setup first (E0).** A small wrapper that calls `SyncNetInstance.evaluate`, saves the windows x 31 distance matrix and the 224 crops, and can take a fixed crop box. Checks before any test: (i) reproduces the saved P13 means within 0.05; (ii) the same clips scored twice give the noise floor; (iii) recompute LSE-C without zero-padded pairs and report the change; (iv) cross-correlate the pipeline's `pyavi` audio with the source wav (flag a lag over 10 ms); (v) look at 5 frames exactly as the network gets them, then compare with `-q:v 2` dumping.

Always report LSE-C, LSE-D, plateau, offset; bootstrap 95% over sentences (3000 resamples). P13 has 36 sentences (meets the 30-item rule); P16 has 10, so anything on frozen clips is **weak** until more are generated. Write thresholds below into the protocol before running.

**E1. Region knockout.** P13 official and m7. Variant A: only a fixed mouth box visible (rest grey 110). Variant B: mouth box grey, rest visible. Same boxes for both arms.
- Pass: if the official-m7 gap in A is under half the full-face gap (CI of the reduction above 0), the gap comes from **outside the mouth**. If it keeps at least 80%, it is in the mouth patch.
- If official B beats its own wrong-audio score by at least 1.0, SyncNet is reading jaw/cheek motion.
- Limit: masked faces are unusual inputs; compare only within a variant, and run the untouched real clip as a reference.

**E2. Audio probes.** (a) Wrong sentence, same voice and language, on natural and frozen clips. (b) For dubbed clips, score against the **footage's own original speech** for those frames.
- Floor: own-audio minus wrong-audio LSE-C is at least 2.0 on at least 90% of clips; otherwise the clip score is too weak to compare.
- Leakage: supported if, against the source speech, m7 beats official by more than 0.3 (CI above 0) and beats its wrong-audio score by more than 0.3. If neither, the source face is not being read.

**E3. Crop jitter and head motion.** P16 clips. (a) One fixed crop box per window, identical across arms. (b) Also align each frame on eyes and nose to the first frame.
- Pass: jitter/motion explains the still-frame gain if frozen-minus-natural (now +1.0 to +1.3) shrinks by at least 50% (CI above 0); under 20% = rejected.
- Also re-run E1-A on frozen and stabilised natural clips: if frozen still wins with only the mouth visible, the **generated mouths themselves differ** (the latent confound).

**E4. Blur ladder and placebo seam.** (a) Gaussian sigma 0/1/2/4 px on the 224 crop, mouth box only, then whole crop (P13 official and m7). (b) On an untouched real clip, composite its own pixels through the tight mask with the generated-style softening or a small colour step, so there is a seam but no new mouth motion.
- Pass: blur matters if sigma 1 moves mean LSE-C by at least 0.4; "insensitive" if sigma 2 moves it under 0.2.
- Seam matters if the placebo lowers real-clip LSE-C by at least 0.3 (CI above 0).

**E5. Encode ladder.** Same frames at x264 crf 14/23/32; audio as direct WAV, AAC, MP3; JPEG dump default vs `-q:v 2`. P13 official and m7.
- Pass: the paste gap is robust if it changes under 0.2 on every rung; encode-dependent if it changes by 0.4 or more. A shift of both arms together is noted but does not affect paired claims.

**Follow-up that needs MuseTalk (not syncnet-only), and the cleanest test of (b):** a 2x2 of reference latent (per-frame / frozen) x background (moving / frozen), at least 30 sentences.

## What I could not verify

- No new web search was possible, so I may have missed studies on static heads, blur, seams or resolution.
- I did not see the shift and rotation curves in 2405.04327 and 2307.09368.
- The local syncnet_python copy was not compared with GitHub.
- Effects of the JPEG dump, MP3 step, zero padding and crop jitter are inferred from code; no scored crop was viewed.
- The section 2 split is post-hoc, means only (no intervals), one face, overlapping footage.
- AV-HuBERT metric code, weight sizes and memory use of the alternative metrics.
