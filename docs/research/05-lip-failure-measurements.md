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
Reading: the mouth opens to roughly half of what the real speaker's does (she is unusually expressive, so true "normal" is lower; calibrate with real speech), and in Spanish the lips almost never close on B/P/M/V. This matches the user's eye-test.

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
