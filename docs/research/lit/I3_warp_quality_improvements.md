# I3: How to improve the jaw warp

2026-12-22. Read-only on the repo. CPU only. Tags: **[view]** I saw it in extracted frames, **[run]** measured by a small CPU script, **[read]** from code or docs, **[infer]** my reasoning. `tb` = `harness/product/tight_batch.py`.

## 0. Bottom line

The owner's liking has support: at 360p the chin keeps real skin and I saw no broken outline or obvious flicker. But the warp is **not a jaw-only warp**:

1. It drags the mouth corners and upper lip, which the paste mask does not follow.
2. It drags the headset mic.
3. It applies about the same correction when the footage is already right (matched audio), so much of it is not about the audio.

## 1. What I looked at

- P22 presenter, `official_`, `m7_`, `w7_` for enre10hb, enph04hb, esph09hb, esre03hb: the frames where w7 differs most from m7, plus samples.
- P23 mismatch, es_marta and es_jordi (headset mics).
- All at 640x360, the only saved size.

| Item | What I saw |
|---|---|
| Teeth | Same soft white blob in m7 and w7 (same generated patch). The warp neither helps nor hurts. Too small to judge detail. [view] |
| Lip doubling | enph04hb w7 frame 8: an extra dark line above the right part of the upper lip, not in m7. [view] Cause: finding 2a. [infer] |
| Under-lip crease | A crescent below the lower lip in enre10hb, enph04hb, esph09hb. It is in m7 too (frame 8, lower down). w7 moves it up, closer to the lip, where it can read as a second lip edge. [view] |
| Chin outline | Clean in the frames seen. w7's chin usually sits higher (shorter face) than m7's. [view] |
| Neck, collar | No clear bending by eye. The w7-m7 difference image shows a small change where the collar meets the left jaw. [view] |
| Mic | **w7 moves and slightly reshapes the mic ball** (es_marta frame 68: higher and flatter than m7). [view] |
| Official paste | Turns Marta's mic into a translucent smudge and Jordi's into a brown smear in the beard. m7 and w7 keep it. A large advantage of mouth-only pasting that SyncNet does not score. [view] |
| Flicker | None obvious in six consecutive frames. Not tested by playback. |

## 2. Measurements behind the failures

**2a. The warp moves the whole lower face.** [run] I ran the repo's `jaw_warp` (tb:60-78) on real cached landmarks (frame 10 of each of 8 cache files), asking for a 7 px chin lift:

| Point | Moved (px) |
|---|---|
| chin (point 8) | 6.3-6.5 |
| mouth corners 48, 54 | 6.4-7.2 |
| cheek beside the corner | 6.3-8.6 |
| upper lip 51 | 1.8-4.3 |
| inner upper lip 62 | 4.3-5.4 |
| nose; 40 px x scale below or beside the jaw | 0 |

A real jaw hinge leaves the upper lip almost still. The anchors (tb:62) include nose, eyes and neck, but nothing on the upper lip or cheeks. Then tb:87 updates only points 55-59 in `rlm`; corners, upper and inner lips stay at their old positions for the mask (tb:89-92). So moved real lip can stick out of the mask. Background movement (H4 finding 3) is fixed.

**2b. The rigid mic moves with the chin.** [run] Template match of the mic ball, w7 against m7, es_marta, 5 mismatch windows: median shift **2.3-3.6 px at 360p (7-11 px at 1080p)**, maximum 6.4 px, upward. A headset is fixed to the skull and should move 0.

**2c. The "footage already correct" case.** [run on existing `disp.csv`; tb:151-152] P23 matched = the person's own voice on the same window, so the ideal warp is near zero.

| Face | mean abs dy, matched / mismatch | signed mean, matched | moving part (std), matched / mismatch |
|---|---|---|---|
| es_marta | 10.2 / 10.8 px | +7.9 | 3.8 / 5.3 |
| es_jordi | 8.2 / 8.2 px | +0.4 | 3.4 / 4.1 |

(Source pixels, 5 windows each.) The static part is at least as large as the moving part. Marta: a constant chin lift. Jordi: signed mean near zero but large per-point values, so likely a shape change [infer]. It is either leftover detector bias or MuseTalk's own jaw shape; both are unrelated to the words. P22's wrong-timing control shares the static part, so "timing matters" still stands. [read, tb:141]

## 3. Ranked improvements

Fix each rule before running. At least 30 pairs for eye tests, sides shuffled. "Flag" = a visible artefact marked by the viewer.

### 1. Hinge the jaw: hold the upper lip, give corners a part, mask follows the flow

```python
low = disp[9:].mean(0)                       # mean movement of points 55-59
up = [49, 50, 51, 52, 53]                    # outer upper lip only (inner points would fight the lower lip)
side = np.array([rl[48], rl[54], (rl[3]+rl[48])/2, (rl[13]+rl[54])/2])
P = np.concatenate([gl[J], side - 0.35*low, rl[up], anchors])
V = np.concatenate([disp, np.tile(0.35*low, (4, 1)), np.zeros((len(up)+len(anchors), 2))])
# return the field F too, then in tight():  rlm[48:68] -= F_at(rlm[48:68])
```
0.35 is a starting guess. Check the field for folding (Jacobian).

**Pass:** synthetic 7 px test: point 51 moves at most 1 px, corners 2-3.5 px, chin at least 6 px; minimum Jacobian at least 0.4; zero doubled-lip flags in 30 pairs; new version picked over current w7 on at least 20 of 30.

### 2. Keep rigid objects on their own layer (mic; later glasses arm, hand)

```python
# occ0: mask drawn once on frame 0 (one box per face). It moves with the skull, not the jaw.
M, _ = cv2.estimateAffinePartial2D(np.float32(lm0[27:48]), np.float32(lm_k[27:48]))
occ = cv2.warpAffine(occ0, M, (W, H), flags=cv2.INTER_NEAREST)
clean = cv2.inpaint(ori, occ, 5, cv2.INPAINT_TELEA)   # do it on the face region only
out = tight(clean, ...)                               # warp and mouth paste
out[occ > 0] = ori[occ > 0]                           # put the object back (feather 1-2 px)
```
Only zeroing the flow under the mask would copy the mic edge into moving skin, hence inpaint first. A headset on a moving head fits the eye-nose transform only roughly [infer]. Hands move on their own and need per-frame detection: out of scope; reject such windows for now.

**Pass:** mic shift against m7 at most 0.5 px at 360p on every frame (now up to 6.4); zero ghost-edge flags on 10 headset clips.

### 3. Remove the static part (null calibration)

```python
D = np.stack([jaw_disp(...) for i in range(N)])   # N x 14 x 2
D = D - np.median(D, axis=0)                      # per point: keep movement only
D = smooth_seq(D); D[:, :, 0] = 0
```
Better, if the footage has sound: take the median from one pass with the person's own audio, once per person, and subtract that. The plain median also removes a real average difference (source mouth more open than the new speech), so test it, do not assume it.

**Pass:** matched condition, mean abs applied dy at most 5 px (now 8-10); mismatch LSE-C not below current w7 by more than 0.1 (lower 95 % bound above -0.15); eye: at least 20 of 30.

### 4. Gain on the moving part (only after 3)

`D *= g`, g in 0.7 / 1.0 / 1.4; keep the 18*s clamp (tb:57). Gain on the current D would also scale the static error.
**Pass:** a g other than 1 picked on at least 20 of 30. Do not choose by SyncNet alone; it may reward exaggeration [infer].

### 5. Head roll and turns

tb:137 keeps image-vertical movement. On a tilted head the jaw axis is not image-vertical.
```python
a = rlm[42:48].mean(0) - rlm[36:42].mean(0); u = np.array([-a[1], a[0]]) / np.linalg.norm(a)
disp = (disp @ u)[:, None] * u
```
Also scale the gain towards 0 when the nose sits far off the jaw midline (strong turn). Do not restore free horizontal movement: it is where detector error lives (H4), and jaw motion in speech is mostly vertical [infer].
**Pass:** on frames with roll over 8 degrees, no more flags than current w7 and picked on at least 20 of 30. Skip if too few such frames exist.

### 6. Later, lower value

- **Temporal filter** (tb:58-59): no lag, and I saw no flicker. Change only if chin frame-to-frame acceleration exceeds 1.2 times the source. **Pass:** ratio at most 1.2 with sync offset unchanged.
- **Colour match** (tb:96-97): one mean shift per frame. I saw no seam at 360p. A mic or beard in the ring can bias it; exclude `occ` pixels. **Pass:** colour step across the mask edge no larger than in the source, and no frame-to-frame jump above 2 grey levels.
- **Softening:** es_marta w7 cheek detail 0.87-0.91 [run, `details.csv`], probably resampling [infer]. Fix 1 should reduce it. **Pass:** at least 0.95.
- **Dense optical flow** (generated crop against real crop) instead of landmarks: not now. Generated skin is smooth, so flow there is weak and carries the same static differences [infer]. **Pass if tried:** matched-condition residual at most half that of fix 3.
- **Speed** [read]: tb:134 recomputes the real-crop landmarks `r68` for every sentence although they depend only on the video. Cache them per video. After the first sentence, this halves the warp's per-sentence landmark calls.

## 4. Cheapest next test

1. **No GPU, minutes:** implement fix 1 and run the synthetic-flow check of 2a. It tells at once whether the anchors work.
2. **One short GPU pass:** save per clip the generated crops, `glms` and `r68` (about 15 MB per 3 s clip uncompressed). Every later paste variant then runs on CPU, with identical mouths across arms. For scale, P22 logged about 140 s paste per sentence for five arms.
3. Arms on es_marta, es_jordi (matched and mismatch) plus presenter sentences: current w7, w7+hinge, w7+hinge+median removal. Then one blind sheet.

Why this one: fixes 1 and 3 attack defects already measured, cost no training, and the saved crops make fixes 2, 4 and 5 nearly free. P23's SyncNet and chin-detail rules cannot see the mic or lip-line faults, so look at the P23 w7 clips by eye as well.

## What I could not verify

- Anything at full resolution: teeth, fine seams, pores.
- Motion by playback. I judged still frames, so jitter and "breathing" may be missed.
- Which clips the owner watched; I did not open the blind review video or its key.
- The cause of the lip line and crease: fits the code, not isolated by an experiment.
- The synthetic test used equal movement at all 14 points; real fields differ per point.
- Whether the static part is detector bias or MuseTalk's jaw shape, and whether removing it helps or hurts sync.
- Matched-condition data covers two faces only. The other six faces, women/men and beard/no-beard effects were not examined.
- Hands, glasses, large head turns: none in the clips seen.
- No web or literature search; prior art is in H1.
