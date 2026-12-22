# J1: MediaPipe instead of DWPose for the 68 face landmarks (2026-12-22)

Module: `harness/product/landmarks_mp.py` (new, **not wired into any pipeline**). Reason: DWPose and S3FD weights rest on non-commercial data (`I1_commercial_licence_audit.md`).

## 0. Bottom line

- The module runs, found a face on **4797 of 4797 frames** (13 videos) and on 481 of 481 real 256 px crops, at about **12 ms per frame on one CPU core**.
- It is **close but not interchangeable**. Mean difference from DWPose: 3.3 % of face width over all 68 points, 2.8 % on the mouth, 4.3 % on the paste jaw points 4-12 (95th percentiles 8.3, 6.0, 10.3 %).
- The crop box differs: **IoU 0.918** mean (5th percentile 0.836). The crop is about **4 % shorter** (top edge lower, bottom edge higher). One face (es_jesus, white beard) is 15 % shorter.
- Jaw points disagree enough that **the jaw-warp results (P19-P25) do not carry over** without re-testing.
- **No visual or lip-sync test was run.** Whether MuseTalk output gets better, worse or stays the same is unknown. Plan and pass rule in section 8.
- DWPose is the reference here, not ground truth. A difference is not by itself a MediaPipe error.

## 1. What was compared

- mediapipe 0.10.18 (`syncnet` env), `mp.solutions.face_mesh`, models shipped inside the package. Nothing downloaded or installed.
- DWPose side: the cached `real_lm` and `coords` in `product_work/w_batch/cache_*.pt` (13 caches, all matched to their videos).
- Videos: en/es driver and real clips, `v10_stock`, 8 faces in `faces_proc`. 25 fps, 250-380 frames each, all frames used. Several videos share a speaker (en_driver/en_real, es_driver/es_real).
- Both point sets truncated to integers, as the pipeline does. "Face width" = width of the cached DWPose box on that frame.
- `face_box` applied to the cached DWPose points reproduces the cached boxes **exactly on every frame** (so the S3FD fallback box was never used on these videos, and the box comparison below measures landmarks only).
- Configurations: tracking or static (detect on every frame), `refine_landmarks` off or on. Static was run on the first 100 frames plus every 10th frame of each video (1651 frames).

## 2. Index map

iBUG 0-67 to MediaPipe mesh indices (full list in the module and in the per-point table below). Set by hand from anatomy; MediaPipe publishes no official 68-point subset. It was **not** tuned to the DWPose data.

## 3. Differences from DWPose

Pooled over all frames, % of face width (mean / 95th percentile), pixels in brackets (mean; faces are 152-638 px wide).

| region | tracking, refine=True (default) | tracking, refine=False |
|---|---|---|
| jaw 0-16 | 5.2 / 11.9 (18 px) | 5.1 / 11.9 |
| **paste jaw 4-12** | 4.3 / 10.3 (14 px) | 4.3 / 9.8 |
| brows 17-26 | 4.7 / 8.0 | 4.2 / 7.1 |
| nose 27-35 | 1.8 / 3.9 (6 px) | 2.0 / 4.3 |
| eyes 36-47 | 1.5 / 3.1 (5 px) | 1.5 / 3.0 |
| outer lip 48-59 | 2.6 / 5.6 | 2.7 / 5.5 |
| inner lip 60-67 | 3.1 / 6.2 | 3.1 / 6.2 |
| **mouth 48-67** | 2.8 / 6.0 (10 px) | 2.8 / 5.9 |
| lower lip 55-59 | 3.1 / 6.1 | 3.3 / 6.3 |
| all 68 | 3.3 / 8.3 (11 px) | 3.3 / 7.7 |

Static mode gives the same picture (all 68: 3.2-3.3 mean).

- **Much of it is a fixed offset.** After removing each video's mean offset per point, the remaining difference is 1.2 % (all 68), 1.2 % (mouth), 1.7 % (paste jaw).
- **Much of the jaw difference is sliding along the contour.** Distance from each DWPose jaw point to the MediaPipe jaw line: 4-12 mean 1.8 %, p95 5.6 %.
- Worst points: 0 and 16 (top of the jaw near the ears, 9-11 %), 9, 3, 13 (6-7 %), inner-lip corner-side points 61, 63, 65, 67 (4-5 %).
- **Mouth paste area** (convex hull of 48-67, dilated as `tight()` does at margin 7): IoU with DWPose 0.82 mean, 0.69 5th percentile. MediaPipe's area is 1.08 times DWPose's, yet covers only 93 % of it on average (82 % at the 5th percentile). With refine=False: IoU 0.79, area 1.18, coverage 96 %.
- **Mouth movement** (per-video correlation over time, mean / worst video): opening 0.85 / 0.58, width 0.83 / 0.48, chin height relative to nose 0.83 / 0.40. The two detectors do not tell the same story about movement; which is right is not known.

## 4. Crop box (MuseTalk rule)

MediaPipe box minus cached box. x in % of box width, y in % of box height; + = right / down. The `+10 px` lower margin is added afterwards by the caller in both cases.

| setting | left | top | right | bottom | 95th pct of abs. difference (l, t, r, b) | IoU mean / p5 | height ratio | width ratio |
|---|---|---|---|---|---|---|---|---|
| tracking, refine=True | -1.8 | +2.9 | -1.0 | -1.2 | 6.1, 7.7, 3.9, 5.2 | 0.918 / 0.836 | 0.959 | 1.008 |
| tracking, refine=False | -0.7 | +2.4 | -1.3 | -1.4 | 3.8, 7.2, 3.9, 3.9 | 0.926 / 0.855 | 0.962 | 0.994 |
| static, refine=True | -0.9 | +4.8 | -1.9 | -2.4 | 5.0, 12.8, 4.6, 8.7 | 0.891 / 0.744 | 0.929 | 0.990 |

In the 256 px crop that MuseTalk sees, the default setting's mean edge shifts are about -5, +7, -3, -3 px (95th percentile 16, 19, 10, 13 px). MuseTalk was run on DWPose-rule crops; the effect of a tighter crop on its output is **not tested**.

The top edge is `2 * y(point 29) - bottom`, so any error in point 29 counts twice.

**Exploratory only, not in the module:** adding a mean offset learned on the *other speakers* (leave-one-speaker-out) lowers the point difference to 2.0 % (all 68) / 1.8 % (mouth) and raises box IoU to 0.931 (refine=True), or 1.9 % / 1.6 % and 0.942 (refine=False). It would mean fitting our constants to DWPose's outputs; check that this is acceptable before using it.

## 5. Jitter (frame to frame)

All frames, % of face width. "2nd diff" (change of velocity) mostly measures shake, not head motion.

| | 1st diff mean, all 68 | 2nd diff mean: all / mouth / jaw 4-12 / point 29 | 2nd diff p95, all | box edges 2nd diff mean (l, t, r, b) |
|---|---|---|---|---|
| DWPose (cached) | 0.99 | 1.19 / 1.36 / 1.19 / 1.17 | 2.72 | 0.56, 1.62, 0.57, 0.92 |
| MP tracking, refine=True | 1.03 | 0.97 / 1.22 / 0.99 / 0.89 | 2.39 | 0.59, 1.06, 0.55, 0.69 |
| MP tracking, refine=False | 1.01 | 0.92 / 1.08 / 1.02 / 0.85 | 2.25 | 0.55, 1.10, 0.63, 0.68 |

- MediaPipe tracking shakes less, mainly at the box top and bottom. The first differences are about equal, so there is no sign of heavy smoothing or lag (lag itself was not measured).
- **Use tracking mode.** Static mode on the first 100 frames of each video: box top 2nd diff 1.57-1.67 %, about the same as DWPose (1.58 %) on those frames.
- Possible reason DWPose shakes (read from the code, not tested): it is given the whole frame as its input box, so a face is only a few dozen pixels in the model's input.

## 6. Speed

Laptop CPU, process pinned to one physical core (2 logical), below-normal priority, while the GPU queue and CPU scoring were running. Time of one call including colour conversion, excluding video decoding.

| setting | median ms | p95 ms |
|---|---|---|
| tracking (either refine) | 12 | 18 |
| static, refine=False | 14 | 21 |
| static, refine=True | 16 | 23 |

9 ms at 606-720 lines, 13 ms at 1080p (tracking). DWPose was **not** timed here, so no speed-up figure is claimed.

## 7. Failures and limits

- **No misses** on the 13 videos. A black image and a noise image correctly gave "no face".
- **Face Mesh alone fails on small faces.** On a synthetic 1920x1080 canvas (10 frames of one face), mesh only: 10/10 at 300 px face width, **0/10 at 150 px and below**. The module's fallback (full-range detector, then mesh on the crop) restored 10/10 at 150, 110 and 90 px, then gave 5, 9, 7 and 10 of 10 at 75, 60, 45 and 30 px: unreliable below about 90 px, so treat `None` as possible. The fallback never triggered on the real videos, and its jitter was not measured.
- **Real 256 px crops** (box + 10 px, every 10th frame): 481/481 found with no padding; padding 25 or 50 % changed nothing. Mouth points on the crop vs on the full frame: 0.9 % (refine=True), 1.3 % (refine=False) of face width. This is why refine=True is the default.
- **Generated mouths**: 600/600 found on crops cut from P23 `official` outputs and 600/600 from `m7` outputs. These are 640-px-wide compressed videos scaled back up, a proxy for the raw 256 px crop. Only detection and self-consistency (0.4-0.5 % between padding settings) were checked, **not point accuracy**.
- **es_jesus** (white beard, headset microphone): MediaPipe puts the chin higher than DWPose (one frame viewed: DWPose sits near the beard's edge, MediaPipe nearer where the skin chin would be). Jaw 4-12 differs by 9 %, crop 15 % shorter, chin-motion correlation 0.40. Which is right cannot be told from this.
- **Not tested:** side views and large head turns, hands or objects over the mouth (beyond the headset), glasses, dark or blurred footage, several faces (the module takes one), non-25 fps video, and accuracy against hand-labelled points.
- The videos are mostly frontal talking heads. 13 videos from about 11 people.

## 8. Plan: same-clip A/B test (not run)

**Question:** does replacing DWPose + S3FD with MediaPipe change how good the tight-paste (margin 7) output is?

Arms, one change between them:
- **D** = current `tight_batch.py` (DWPose).
- **M** = a **copy** of it where source landmarks, crop box, latents, generated-crop landmarks and paste mask all come from `landmarks_mp` (tracking + refine=True on source frames; a second instance with `static=True` on generated crops).

Integration traps:
1. **Use a new `--work` folder.** The cache key depends only on the video, so M would silently reuse DWPose boxes and latents.
2. Do not import `musetalk.utils.preprocessing` in M.
3. **The `musetalk` env has no mediapipe.** Either clone the env and add `mediapipe==0.10.18` (an install: ask the owner), or compute landmarks in the `syncnet` env and pass them by file (two passes, because generated crops need landmarks too).
4. Store points as `np.int32`. If a generated crop returns `None`, count it and paste nothing on that frame; if a source frame returns `None`, stop.
5. For the licence goal, also remove the `FaceParsing` import (I1 section 4). Keep the `official` arm out of M.

Steps:
1. Smoke test on one item; look at the frames of both arms.
2. 8 faces x 5 sentences = **40 items**, 3 s clips, same audio and source frames as P23. Item "matched" condition only.
3. Objective checks (research use only): SyncNet confidence and offset per item, paired; count of missed detections; mouth and chin detail ratios computed with the **same** (cached DWPose) points for both arms.
4. Owner: blind pairs, random left/right, answers "A better / B better / no difference", key kept private.
5. Design audit before the GPU run and result audit after (`RESEARCH_RULES.md` 17); log to `results/ledger.csv`.

**Pass rule (write into the journal before running).** `b` = items where the owner prefers D, `c` = items where the owner prefers M.
- **Pass (M can replace D):** `b - c <= 4`, no face with D preferred on 4 or more of its 5 items, mean paired SyncNet confidence (M - D) has a bootstrap 95 % lower bound above -0.3, offset unchanged, and zero missed frames.
- **Fail:** `b - c >= 10`, or any of: a face with D preferred on 5 of 5, a missed source frame, visible seams or jumps that D does not have.
- **Otherwise inconclusive** (not a pass).

If it fails: run the two halves separately (M boxes/latents with D mask points, and the reverse) to find which part hurts. Only then consider the offset correction of section 4, on speakers not used to fit it. If it passes, the jaw warp still needs its own re-test before being used with M.

## 9. Reproducing

The analysis scripts (`j1_run.py`, `j1_an.py`, `j1_an2.py`, `j1_tab.py`) and raw landmark arrays (`j1_*.npz`) are in the session scratchpad, `C:/Users/anaim/AppData/Local/Temp/claude/s/749709864088/scratchpad`, which may be cleared. They were not copied into the repo and nothing was added to `results/`. MediaPipe's licence and model cards were not checked again here (see I1).

## Appendix

### Per video (default setting: tracking, refine=True)

| video | frames | face width px | mean diff all / mouth / jaw 4-12 (% face width) | box IoU mean | top edge / bottom edge shift (% box height, + = lower) | crop height ratio | mouth hull IoU mean | mouth-opening correlation | chin-motion correlation |
|---|---|---|---|---|---|---|---|---|---|
| en_driver | 377 | 367 | 3.4 / 2.5 / 3.6 | 0.910 | +3.7 / -0.4 | 0.958 | 0.85 | 0.89 | 0.86 |
| en_kendra | 379 | 255 | 2.9 / 2.7 / 4.1 | 0.935 | +2.9 / -1.1 | 0.960 | 0.78 | 0.68 | 0.89 |
| en_omar | 379 | 638 | 2.8 / 2.9 / 2.5 | 0.970 | +0.1 / -1.4 | 0.985 | 0.86 | 0.95 | 0.88 |
| en_real | 377 | 371 | 3.2 / 2.4 / 3.6 | 0.908 | +3.6 / -0.7 | 0.957 | 0.88 | 0.89 | 0.87 |
| en_sudha | 380 | 189 | 3.3 / 3.0 / 4.9 | 0.945 | -0.6 / -1.1 | 0.995 | 0.75 | 0.90 | 0.72 |
| en_william | 380 | 152 | 3.4 / 3.8 / 3.5 | 0.923 | +3.8 / -1.2 | 0.950 | 0.73 | 0.83 | 0.94 |
| es_driver | 378 | 430 | 3.3 / 2.4 / 4.1 | 0.920 | +2.4 / -0.7 | 0.969 | 0.88 | 0.92 | 0.95 |
| es_gema | 380 | 333 | 3.1 / 3.0 / 3.0 | 0.944 | +0.8 / -0.1 | 0.991 | 0.84 | 0.92 | 0.80 |
| es_jesus | 380 | 350 | 4.4 / 3.1 / 9.2 | 0.818 | +8.4 / -6.0 | 0.855 | 0.78 | 0.83 | 0.40 |
| es_jordi | 380 | 300 | 3.5 / 3.0 / 5.7 | 0.928 | +2.4 / -1.4 | 0.962 | 0.74 | 0.58 | 0.80 |
| es_marta | 380 | 333 | 3.3 / 3.1 / 3.7 | 0.895 | +4.0 / -0.6 | 0.954 | 0.85 | 0.94 | 0.83 |
| es_real | 377 | 434 | 3.2 / 2.3 / 4.0 | 0.921 | +2.5 / -0.7 | 0.968 | 0.89 | 0.90 | 0.93 |
| v10_stock | 250 | 367 | 3.5 / 2.5 / 3.6 | 0.914 | +3.3 / -0.1 | 0.965 | 0.84 | 0.86 | 0.93 |

### Per point (tracking, all 4797 frames; % is of DWPose box width on that frame)

`dx, dy` = mean offset MediaPipe minus DWPose (+ = right / down). `resid` = mean distance left after removing each video's mean offset for that point (the frame-varying part).

| iBUG | MP index | refine=True mean % | p95 % | mean px | p95 px | dx % | dy % | resid % | refine=False mean % | p95 % |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 162 | 9.0 | 13.1 | 33 | 60 | -1.5 | -8.4 | 1.9 | 9.0 | 12.9 |
| 1 | 234 | 3.2 | 6.4 | 11 | 23 | -0.9 | -0.3 | 1.7 | 2.9 | 5.7 |
| 2 | 93 | 4.3 | 7.9 | 16 | 35 | -1.2 | -2.8 | 1.7 | 4.6 | 7.8 |
| 3 | 58 | 7.5 | 10.9 | 25 | 38 | +1.3 | +6.8 | 1.6 | 6.3 | 10.0 |
| 4 | 172 | 4.8 | 7.5 | 16 | 27 | +1.6 | +3.8 | 1.4 | 3.7 | 6.9 |
| 5 | 136 | 3.2 | 8.0 | 11 | 31 | -1.6 | -1.9 | 1.4 | 4.1 | 7.4 |
| 6 | 149 | 2.9 | 9.2 | 10 | 31 | +0.8 | -1.2 | 1.6 | 3.2 | 8.1 |
| 7 | 148 | 3.7 | 10.1 | 12 | 33 | +1.1 | -1.1 | 1.9 | 3.9 | 8.7 |
| 8 | 152 | 4.4 | 12.5 | 15 | 41 | -3.1 | -1.8 | 2.1 | 4.8 | 11.6 |
| 9 | 377 | 7.1 | 14.8 | 24 | 49 | -6.8 | +0.1 | 2.0 | 6.9 | 14.1 |
| 10 | 378 | 5.0 | 10.6 | 16 | 35 | -4.6 | +0.4 | 1.7 | 4.8 | 9.9 |
| 11 | 365 | 2.1 | 5.0 | 8 | 23 | -0.2 | -0.8 | 1.4 | 2.8 | 5.3 |
| 12 | 397 | 5.4 | 8.0 | 18 | 30 | -3.0 | +3.9 | 1.4 | 4.7 | 7.9 |
| 13 | 288 | 7.0 | 10.0 | 24 | 39 | -2.1 | +6.4 | 1.4 | 6.2 | 9.6 |
| 14 | 323 | 4.3 | 7.8 | 15 | 30 | +0.1 | -3.8 | 1.3 | 4.9 | 7.7 |
| 15 | 454 | 3.0 | 6.3 | 10 | 21 | -1.0 | -1.7 | 1.4 | 3.4 | 5.8 |
| 16 | 389 | 11.3 | 16.0 | 40 | 60 | -2.8 | -10.6 | 2.0 | 11.4 | 15.4 |
| 17 | 71 | 5.0 | 8.7 | 18 | 35 | -3.7 | -2.7 | 1.5 | 4.3 | 7.4 |
| 18 | 63 | 4.4 | 7.3 | 16 | 28 | -4.1 | -1.3 | 1.1 | 3.8 | 5.9 |
| 19 | 105 | 5.9 | 8.8 | 21 | 36 | -5.2 | -2.6 | 1.1 | 5.1 | 7.5 |
| 20 | 66 | 5.4 | 8.0 | 20 | 35 | -4.3 | -3.1 | 1.0 | 4.6 | 7.2 |
| 21 | 107 | 4.3 | 6.3 | 16 | 29 | -1.6 | -3.8 | 0.9 | 3.9 | 5.7 |
| 22 | 336 | 3.6 | 5.0 | 13 | 22 | +0.3 | -3.3 | 0.9 | 3.6 | 5.0 |
| 23 | 296 | 4.3 | 6.6 | 15 | 28 | +3.0 | -2.8 | 1.0 | 3.9 | 5.9 |
| 24 | 334 | 4.9 | 7.4 | 17 | 31 | +4.0 | -2.5 | 1.1 | 4.4 | 6.4 |
| 25 | 293 | 3.6 | 5.9 | 13 | 23 | +3.1 | -1.4 | 1.0 | 3.2 | 5.0 |
| 26 | 301 | 5.7 | 9.0 | 20 | 35 | +4.1 | -3.4 | 1.5 | 5.5 | 8.9 |
| 27 | 168 | 3.2 | 4.8 | 11 | 26 | -0.3 | -3.0 | 0.9 | 3.7 | 5.4 |
| 28 | 197 | 1.4 | 2.8 | 5 | 9 | -0.3 | -0.6 | 0.9 | 1.7 | 3.2 |
| 29 | 5 | 2.0 | 3.7 | 7 | 13 | -0.4 | +1.3 | 1.0 | 1.8 | 3.7 |
| 30 | 4 | 1.4 | 3.0 | 5 | 10 | -0.1 | -0.1 | 1.0 | 1.5 | 3.0 |
| 31 | 75 | 2.1 | 3.7 | 7 | 16 | +1.0 | -1.6 | 0.9 | 2.3 | 3.6 |
| 32 | 97 | 1.3 | 2.6 | 4 | 9 | -0.4 | +0.1 | 0.9 | 1.1 | 2.1 |
| 33 | 2 | 1.3 | 2.6 | 4 | 9 | -0.2 | -0.2 | 0.9 | 1.2 | 2.4 |
| 34 | 326 | 1.3 | 2.6 | 4 | 9 | -0.0 | +0.2 | 0.9 | 1.3 | 2.8 |
| 35 | 305 | 2.5 | 4.7 | 9 | 19 | -1.6 | -1.8 | 0.9 | 2.9 | 5.0 |
| 36 | 33 | 1.2 | 2.3 | 4 | 8 | -0.0 | -0.1 | 0.8 | 1.5 | 2.7 |
| 37 | 160 | 2.4 | 3.8 | 8 | 15 | -1.7 | +1.2 | 0.8 | 2.3 | 3.9 |
| 38 | 158 | 2.1 | 3.5 | 7 | 13 | -1.9 | +0.6 | 0.8 | 2.2 | 3.7 |
| 39 | 133 | 1.0 | 2.1 | 3 | 6 | -0.0 | -0.1 | 0.8 | 1.2 | 2.2 |
| 40 | 153 | 1.1 | 2.3 | 4 | 8 | -0.6 | +0.0 | 0.8 | 1.2 | 2.4 |
| 41 | 144 | 1.5 | 2.7 | 5 | 10 | -1.1 | +0.0 | 0.8 | 1.7 | 3.0 |
| 42 | 362 | 1.3 | 2.7 | 4 | 8 | -0.5 | -0.1 | 0.8 | 1.0 | 2.0 |
| 43 | 385 | 1.6 | 2.8 | 5 | 11 | +1.1 | +0.5 | 0.8 | 1.6 | 2.9 |
| 44 | 387 | 1.7 | 3.0 | 6 | 11 | +0.9 | +0.9 | 0.8 | 1.7 | 3.1 |
| 45 | 263 | 1.5 | 3.1 | 5 | 9 | -0.8 | -0.3 | 0.8 | 1.4 | 2.7 |
| 46 | 373 | 1.2 | 2.7 | 4 | 8 | -0.0 | -0.2 | 0.8 | 1.3 | 2.5 |
| 47 | 380 | 1.2 | 2.7 | 4 | 8 | -0.3 | -0.3 | 0.8 | 1.2 | 2.3 |
| 48 | 61 | 1.7 | 3.1 | 6 | 11 | +0.6 | +0.5 | 1.0 | 1.5 | 2.8 |
| 49 | 39 | 2.3 | 4.9 | 7 | 15 | +0.9 | -1.4 | 1.1 | 2.4 | 4.2 |
| 50 | 37 | 2.6 | 5.9 | 8 | 14 | -1.5 | -1.3 | 1.2 | 2.8 | 4.4 |
| 51 | 0 | 2.0 | 4.9 | 6 | 11 | -0.0 | -0.7 | 1.3 | 1.8 | 3.5 |
| 52 | 267 | 2.7 | 5.9 | 9 | 16 | +1.5 | -1.4 | 1.3 | 2.6 | 4.2 |
| 53 | 269 | 2.5 | 5.3 | 8 | 15 | -1.5 | -1.3 | 1.1 | 2.6 | 4.5 |
| 54 | 291 | 1.8 | 4.0 | 6 | 14 | -1.3 | +0.3 | 1.1 | 1.6 | 3.2 |
| 55 | 405 | 4.7 | 6.9 | 17 | 36 | -3.5 | +2.8 | 1.2 | 5.0 | 7.1 |
| 56 | 314 | 2.6 | 4.5 | 9 | 21 | -1.8 | +1.2 | 1.2 | 3.1 | 5.0 |
| 57 | 17 | 1.7 | 3.5 | 6 | 13 | +0.1 | +0.5 | 1.3 | 1.8 | 4.2 |
| 58 | 84 | 2.4 | 4.5 | 9 | 22 | +1.5 | +1.2 | 1.3 | 2.5 | 5.0 |
| 59 | 181 | 4.1 | 6.9 | 15 | 35 | +2.8 | +2.7 | 1.3 | 3.9 | 7.0 |
| 60 | 78 | 1.6 | 2.9 | 5 | 10 | +0.5 | +0.2 | 1.0 | 1.6 | 3.3 |
| 61 | 82 | 4.2 | 6.3 | 15 | 32 | +3.9 | -0.8 | 1.2 | 4.1 | 5.8 |
| 62 | 13 | 1.6 | 3.4 | 5 | 11 | +0.1 | -0.4 | 1.2 | 1.2 | 2.6 |
| 63 | 312 | 4.9 | 6.7 | 17 | 30 | -4.6 | -0.6 | 1.1 | 5.2 | 6.9 |
| 64 | 308 | 1.7 | 3.8 | 5 | 13 | -1.1 | +0.0 | 1.0 | 1.8 | 3.7 |
| 65 | 317 | 5.1 | 6.9 | 17 | 32 | -4.8 | -0.0 | 1.3 | 5.2 | 7.0 |
| 66 | 14 | 1.7 | 4.0 | 5 | 11 | +0.1 | -0.7 | 1.3 | 1.5 | 3.2 |
| 67 | 87 | 4.4 | 6.9 | 16 | 35 | +4.1 | -0.2 | 1.3 | 4.1 | 6.4 |
