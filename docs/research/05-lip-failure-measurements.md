# Measuring why the lips fail (2026-12-16)

Context: user reviewed the 10 MuseTalk 1.5 clips. Video/identity fine; **lips not acceptable**; Spanish worst. SyncNet LSE-D/C (doc 02) is too blunt: papers also note LatentSync gets the best LSE-C yet has inconsistent closure, and no standard closure metric exists for open 2D lip-sync models (closest: bilabial-closure scores in 3D face-animation papers, NVIDIA Audio2Face-3D, EA Voice2Face). So we built one. All numbers **[measured]** unless tagged. Tool: `harness/eval/closure_metric.py`.

## 1. The metric (v0, first guesses, uncalibrated)
Force-align the known script to the audio (torchaudio MMS_FA, multilingual) -> time of every letter. Track the inner-lip gap per frame (MediaPipe FaceMesh landmarks 13/14, divided by mouth width). For every bilabial letter (p, b, m; also v in Spanish) check whether the gap drops under 0.05 within +-80 ms.
Outputs per clip: **closure_rate** (share of B/P/M that really close), **closure_depth** (min gap in window / median speech gap, 0 = shut), **art_p90** (how wide the mouth opens), **env_corr** (does mouth motion follow loudness).
Limits: letter-based not phoneme-based (English spelling adds noise); threshold 0.05 is a guess; we have **no real speech video with audio** to calibrate against (the stock clip is silent). Treat as a screening tool, not a verdict.

## 2. Baseline MuseTalk 1.5 (10 clips, moving source)
| | B/P/M events | lips actually close | mean closure_depth | art_p90 | env_corr |
|---|---|---|---|---|---|
| English (5 clips) | 24 | **10 (42%)** | 0.75 | 0.17 | 0.20 |
| Spanish (5 clips) | 27 | **2 (7%)** | 0.79 | 0.16 | 0.24 |
| Real source clip (talking, silent) | - | closed frames 4% | - | **0.36** | - |
~~Reading: the mouth opens to roughly half ...~~ **RETRACTED, see section 6**: the 0.36 reference was the Pexels woman, an unusually expressive talker, not a real norm. Real Spanish speakers have art_p90 about 0.155, the same as MuseTalk. Under-articulation is NOT supported. Closure is what differs.

## 3. Voice vs model (same Spanish text, 6 voices, neutral still source)
| voice | LSE-D | LSE-C | closure_rate (of 12) |
|---|---|---|---|
| en-US-AvaMultilingual | 8.19 | **6.10** | 0.17 |
| en-US-EmmaMultilingual | 8.54 | 5.46 | 0.25 |
| es-MX-Dalia | 8.34 | 5.26 | 0.17 |
| es-ES-Alvaro | 7.98 | 5.16 | 0.25 |
| es-ES-Elvira (original) | 8.47 | 5.17 | 0.17 |
| es-ES-Ximena | 9.09 | 4.52 | 0.17 |
**The voice changes sync confidence by up to 1.6 points but closure stays at 17-25% for every voice.** So: bad voices cost sync score, but the missing closure is the model. (One run per voice, one sentence pair: indicative only.)

## 4. Source-clip experiments (MuseTalk own knobs)
Neutral still frame as source vs the moving, smiling video (EN s02 / ES s06): LSE-C 5.56 / 4.89 vs 4.92 / 4.50 (modest gain), LSE-D 7.41 / 7.92 vs 7.91 / 8.32. `--parsing_mode raw` and `--extra_margin 25` made no meaningful difference (within noise; n=1 each). Visually, the neutral still gives a small pursed mouth that barely opens: the reference frame's mouth shape strongly constrains the output (leakage), but a calm source does not fix under-articulation.

## 5. Where this leaves the research question
"Can a small model get proper lips?" Observed failure modes of a small model (MuseTalk, one-step latent inpainting, 256 px): (a) no closure on bilabials, worse in Spanish, (b) under-articulation, (c) soft teeth, (d) reference-frame mouth leakage. These are separable and now measurable (a, b, d), which is the first prerequisite for fixing them.
Candidate directions, ranked by what fits 8 GB / EUR 0:
1. **Calibrate and publish the closure/articulation benchmark** (needs real speech videos in EN+ES with audio; the user's own recordings are enough to start). Cheap, novel enough (no open 2D lip-sync closure benchmark found in one search; not proof), and it is the yardstick for everything else.
2. **Test big vs small on the same yardstick**: LatentSync 1.5 (needs ~16 GB free disk), then check whether size actually buys closure or whether it is objective/data (LatentSync trains with SyncNet loss, which rewards sync not closure).
3. **Targeted fine-tune of the small model**: LoRA/adapter on MuseTalk's UNet with a loss weighted toward bilabial frames (the plan's E1 idea moved from inference to training). MuseTalk's reported full training memory (54-80 GB/GPU) is for full training [secondary]; an adapter with gradient checkpointing and tiny batch might fit 8 GB **[assumption, to test]**. Needs Spanish + English talking video with audio; LIP-RTVE (Spanish, ~13 h) is NDA-gated [paper/repo], HDTF-style English is public.
4. **Distillation** (big teacher -> small student): Lip Forcing reports a 1.3B student at 31 FPS and a SyncNet-based reward in the distillation, but its 14B teacher/student needs far more than 8 GB and the 1.3B weights are not released [paper/repo, 2026-07]. Watch for the release.
5. Teeth/mouth restoration add-on (HDTR-Net style) for softness; general face restorers reportedly weak on teeth and flicker [paper].

## 6. Calibration on real speakers (corrects section 2) [measured]
Source: 7 Wikitongues interview clips from Wikimedia Commons (CC BY / CC BY-SA, real people facing camera, real speech with audio, 20 s segments, Whisper-small transcripts, internal testing only). Files in `testset/real/` (not in git). Tool: `harness/eval/run_real_calibration.py`. Results: `results/real_speakers_closure_calibration*.csv`.
Usable: Spanish Andrea, David (large faces); English Sam, William (small faces, noisy), Sandra, James (James has only 3 B/P/M events). Spanish Regina excluded: she looks down, face tracker found her in 18% of frames.
| | B/P/M events | closure_depth | art_p90 |
|---|---|---|---|
| Real Spanish (Andrea, David) | 42 | **0.23, 0.28** | 0.154, 0.157 |
| Real English (Sam, William, Sandra, James) | 38 | 0.34, 0.45, 0.14, 0.73 | 0.30, 0.24, 0.43, 0.28 |
| MuseTalk Spanish (5 clips) | 27 | **0.79** (0.51-1.01) | 0.14-0.21 |
| MuseTalk English (5 clips) | 24 | **0.75** (0.54-0.98) | 0.13-0.21 |
Findings:
1. **Closure depth is the metric that separates real from generated.** Real speakers' lips reach about 25-40% of their normal speech gap at B/P/M; MuseTalk's reach about 75-80%, i.e. almost no extra closing. Holds in both languages.
2. **Closure *rate* at a fixed 0.05 threshold is confounded**: real Spanish speakers' median speech gap (0.045-0.08) is already near the threshold, so they score 100% trivially. Use depth, not rate (v0 metric design flaw found by calibration; closure_rate kept in CSVs but should not be quoted).
3. **Under-articulation retracted** (see section 2).
4. Spanish is not harder than English for the *model* in this metric (depth 0.79 vs 0.75); the Spanish SyncNet weakness (LSE-C 4.6 vs 5.8) may be partly the TTS voice (section 3) and partly SyncNet's own English bias [assumption].
Limits: 4 English speakers with small/low-res faces and mixed-language speech; letter-based alignment; one tracker (MediaPipe); real clips are casual speech vs scripted TTS sentences; 6 real speakers total.

## 7. Real human voices through MuseTalk; SyncNet on real video; audio shift [measured]
Same audio as the real clips (20 s each) drives MuseTalk on the neutral still. Same-audio comparison, real mouth vs MuseTalk mouth:
| speaker | real closure_depth | MuseTalk closure_depth | real LSE-D / LSE-C | MuseTalk LSE-D / LSE-C |
|---|---|---|---|---|
| Andrea (ES) | 0.23 | 0.74 | 8.72 / 5.65 | 9.47 / 4.09 |
| David (ES) | 0.28 | 0.66 | 8.19 / 4.96 | 8.41 / 3.40 |
| Sandra (EN) | 0.14 | 0.69 | 7.29 / 6.85 | 8.20 / 4.96 |
| Sam (EN) | 0.34 | 0.61 | 9.51 / 4.13 | 9.33 / 3.31 |
1. **The closure defect survives real human voices** (depth 0.6-0.74 vs 0.14-0.34 real). So it is not the TTS voice; it is the model.
2. **It is language-independent in this metric.** The earlier "Spanish closure rate 7% vs English 42%" came from the flawed closure_rate (section 6, point 2); do not quote it.
3. **SyncNet barely separates real from generated on casual speech**: real clips score LSE-C 4.1-6.9, MuseTalk 3.3-5.0 (earlier belief "real is about 8" came from clean lab datasets, not interview webcams). A mouth that never really closes still gets a similar SyncNet score. This supports building a closure-specific metric.
4. **Audio shift is not a free win.** MuseTalk output always reads -2 frames (80 ms) on SyncNet vs 0 for real video. Shifting the audio by -80 ms makes the reading 0 but LSE-C does not improve (4.92 -> 4.92, 4.09 -> 3.90), so the offset is probably SyncNet reading MuseTalk's mouth shapes, not a lag to fix.

## 8. The lips are wrong in more ways than closure (user review + first look) [observed, 1 sentence]
User watched all 10 MuseTalk clips: every one rates below 5/10 because of the lips alone; the mouth "hovers over the face" and feels bizarre in several ways. Closure depth (sections 6-7) captures only one of them. Zoomed side-by-side (real source / MuseTalk / LatentSync, s02, `frames/seam/zoom_all.png`, outside git):
- mouth narrower and more pursed than the real one (both models);
- teeth absent (MuseTalk) or a small blur (LatentSync) where the real mouth shows clear teeth;
- lower face smoother and slightly paler than the real skin (pores/freckles lost): a soft patch on a sharp face, the likely "hovering" look.
Quick measurement (`harness/eval/patch_check.py`, 80 frames, generated vs real source, Laplacian sharpness, 1 clip): mouth box 0.22x (MuseTalk) / 0.21x (LatentSync) of real sharpness; chin box 0.60x / 0.58x; eye-area control 0.82x / 0.47x. Reading: MuseTalk softens the lower face specifically (chin 0.60 vs eyes 0.82); LatentSync softens the whole frame (eyes 0.47). Confound: the mouth box sharpness also drops simply because the generated mouth shows less teeth/edge; chin is the cleaner number. Motion ("hovering" while moving) NOT measured yet.
To measure next: patch blur vs rest of face (all clips), colour match at the seam, mouth-patch jitter relative to head motion, teeth visibility, mouth width vs source. Then re-rank directions: a closure-only fix would not lift these clips above 5/10.

## 9. LatentSync 1.5 vs MuseTalk 1.5, same 10 sentences, same moving source clip [measured]
LatentSync 1.5, 20 steps, fp16, 2080 Super: 138-201 s per 3-5 s clip, peak VRAM 6.5-6.9 GB (fits 8 GB). Needed two Turing patches (fp16 gate `>7` to `>=7`; attention locked to FlashAttention, now also allows efficient/math), both in `setup_latentsync.ps1`. Results: `results/latentsync15_*.csv`.
| | MuseTalk EN | LatentSync EN | MuseTalk ES | LatentSync ES | real speakers |
|---|---|---|---|---|---|
| SyncNet LSE-D (lower better) | 8.06 | **7.01** | 8.68 | **7.03** | 7.3-9.5 |
| SyncNet LSE-C (higher better) | 5.75 | **7.32** | 4.58 | **6.60** | 4.1-6.9 |
| closure_depth (lower = lips close more; real 0.14-0.34) | 0.75 | **0.39** | 0.79 | **0.45** | ES 0.23-0.28 |
1. **LatentSync is clearly better on both measures, in both languages**, and the gap is bigger in Spanish (LSE-C +2.0 vs +1.6). Closure depth roughly halves but is still above real speakers.
2. Caveat: LatentSync is trained with a SyncNet loss, so SyncNet favours it by construction; its LSE-C now exceeds real video. Closure depth is the fairer comparison. Per-clip B/P/M counts are only 2-9, so single clips are noisy (range 0.23-0.62).
3. It does not fix the other defects: soft lower face, missing/blurry teeth, small mouth (section 8). Human ratings still needed: whether this lifts clips above 5/10 is unknown.
