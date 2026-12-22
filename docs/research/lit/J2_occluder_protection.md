# J2: keep headset mics still during the jaw warp

2026-12-22. CPU only, single thread, no installs, no new models. Code: `harness/product/occluder_mask.py` (OpenCV + numpy, runs in both the `musetalk` and `syncnet` envs). Test images are only in the session temp folder (real people, not in the repo).

## 0. Bottom line

- The mic ball was protected on all four mic wearers. Jordi (black mic on black beard) is the weak case.
- The four people without a mic got an empty mask with the clip-level prior, so their output would not change.
- A hard cut-out is **not enough**. Zeroing the flow inside the mask leaves a ghost edge. Freezing only the mic **breaks a thin wire in two** (Marta). What worked: fade the warp's flow out smoothly around the mic and along the line to the ear (`hold_weight`).
- **Price:** the jaw on the mic side mostly stops moving. On Jesus the chin keeps only about 70 % of its movement.
- Tuned and tested on the same four clips. Not proven on new footage. No full render, SyncNet score or human rating.
- It is **not shown** that mic dragging is why warp recovery is worse on mic wearers. In P25 that group is also the Spanish group, and a mic near the mouth may hurt generation and SyncNet by itself. Because of the price above, recovery could even go down.

## 1. How it works

1. Line each frame up on the head (nose and eyes), face width = 256 px.
2. Find solid, round, black, colourless blobs below the nose, within 0.44 face widths of the mouth, outside the mouth opening, darker than their surroundings.
3. `build_prior` (once per clip, 40 frames): keep a blob only if it shows up at the same head position in at least 25 % of frames. A mic is fixed to the skull; lips and shadows are not.
4. `occluder_mask` (per frame): place the known ball shape (template match, or a guess from head turn when the match is weak), then take this frame's real outline where the ball stands alone. Add the boom wire where found.
5. `hold_weight` (per frame): 1 = no movement within 0.04 face widths of the mask and of a line from the ball to the ear; fades to 0 at 0.16.

## 2. What I tried and what I saw

Finding the mic:

| Tried | Result |
|---|---|
| "Dark and colourless" alone | Finds every mic, also hair (Marta, Gema) and much of Jordi's beard |
| Single frame + shape rules | Mic found 16/16 frames on Marta, Jesus, Gema; only 6/16 on Jordi. False blobs: 3 on Jordi, 3 on a non-mic face (Kendra). Not safe alone |
| Clip prior, first version | Extra false blobs: dark hair behind Marta's ear, shadow under Jordi's jaw. Fixed by the near-the-mouth rule |
| MediaPipe selfie segmentation | Not tried: it separates person from background, and the mic is part of the person. No hair model ships in the package, and MediaPipe is missing from the `musetalk` env |

Per face, clip prior (16 frames by eye, plus the weakest, smallest and largest masks out of 143 frames):

| Face | Ball | Wire found as pixels | False positives |
|---|---|---|---|
| es_marta | Caught; in frame 230 a sliver of the edge (a few px) is outside | Only a short stem (the boom line in step 5 covers the rest) | When the head turns and the ball sits on dark hair, the mask grows into the hair |
| es_jordi | Caught in the clear frames. Against the beard the lower edge cannot be checked, and the circle can sit about 15 px high | Missed (runs through the beard) | Some beard around the ball is frozen |
| es_jesus | Caught | Caught on the face part | None seen |
| es_gema | Caught | Caught, down towards the ear loop | A tiny tab at the lip corner in a few frames |
| en_kendra, en_omar, en_sudha, en_william | No mic | - | Empty mask |

No teeth were masked in the frames viewed. No lips either, apart from Gema's corner tab.

Margins (share of prior frames where a blob was found, whole-clip prior):
- Real mic: Marta 0.93, Jesus 1.0, Gema 1.0, **Jordi 0.38-0.40**.
- Highest false blob on any face: 0.15. The cut is 0.25, so Jordi passes by little.
- With a prior built from only 3 s, Jordi's mic can fail (0.16-0.58) and false blobs reach 0.32. **Always build the prior on the whole clip.**

Stability (25 consecutive frames): largest frame-to-frame change in mask area 17 % Marta, 8 % Jordi, 7 % Gema, 1 % Jesus. Not checked by playback.

## 3. Effect on the warp

Test: the repo's `jaw_warp` with a made-up jaw move of about 10 px at 1080p (7 x scale). No generated mouth.

Plain warp moves the mic ball by a median of 11 (Marta), 8 (Jordi), 11 (Jesus) and 10 px (Gema).

| Method | Mic moves | Seen |
|---|---|---|
| Zero the flow inside the mask | 0 | Clear double edge above ball and wire (ghost mic) |
| Paint the mic out, warp, put it back | 0 | No ghost, but a grey smear on Jesus's lip |
| Freeze mic and its "warp shadow" with a hard edge | 0 | Clean ball, but **Marta's wire is visibly broken** |
| **`hold_weight` fade** | 0 | No ghost, smear or break, also at double the movement. At double movement Marta's lip corner next to the mic is distorted (the mouth paste covers that area; not checked) |

Share of jaw movement kept with `hold_weight` (3 frames per face):

| Face | Chin | Jawline, mic side | Jawline, other side |
|---|---|---|---|
| es_marta | 1.00 | 0.26 | 1.00 |
| es_jordi | 1.00 | 0.00 | 1.00 |
| es_jesus | 0.69 | 0.00 | 1.00 |
| es_gema | 1.00 | 0.02 | 1.00 |

So the jaw can look lopsided. A real boom mic sits on that side; this is the main thing for the eye test to judge. Smaller `near`/`far` keep more movement but bring the ghost edge closer.

**The mouth paste also covers the mic.** Using real mouth landmarks as a stand-in for the m7 paste mask, the share of the occluder mask under it is (median / max): Gema 16 / 22 %, Jesus 9 / 25 %, Marta 1 / 10 %, Jordi 0 / 3 %. The mask includes a small safety rim, so part of this is rim. So put the mic back after the paste, for m7 as well as w7.

**Collars:** not built. Measured below Jordi's chin, asking for 8 px: moved 7.1 px at the chin, 4.0 at 0.05 face widths below, 0.5 at 0.10, 0 from 0.15. Only a very high collar or a collar beside the jaw could move.

**Not handled:** hands (MediaPipe hand models exist in the `syncnet` env; no hand footage to test), pale or skin-coloured mics, black objects that are not roughly round, lapel mics, glasses arms. A black beard patch or large mole near the mouth that passes the shape rules would be frozen.

Cost per 1080p frame on the busy laptop: mask 60-110 ms with a mic, about 5 ms without; `hold_weight` 2-30 ms; `build_prior` about 1-1.5 s per clip.

## 4. How to integrate (not applied)

In a copy of `tight_batch_v2.py`, behind a new `--protect` flag:

```python
from occluder_mask import build_prior, occluder_mask, hold_weight, put_back

# once, after frames and real_lm are loaded (and after the --freeze line)
occ_prior = build_prior(frames, real_lm)

# jaw_warp: add an argument hold=None and replace "F = F * w" by
F = F * w if hold is None else F * w * (1 - hold[y1:y2, x1:x2, None])

# tight(..., occ=None, hold=None)
src = ori                                          # first line: the untouched frame
ori = jaw_warp(ori, rlm, disp, s, region in ("u", "s"), hold)   # existing warp line
...
if occ is not None: out = put_back(src, out, occ)  # last step, after the mouth paste
return out

# render loop, once per frame, passed to every tight() arm
occ = occluder_mask(frames[S + i], real_lm[S + i], occ_prior) if a.protect else None
hold = hold_weight(occ, real_lm[S + i]) if a.protect else None
```

The mouth-mask points `rlm` are still shifted by the full `disp` in `tight()`; the hold does not change the lower-lip area much, but look at it in the first render. Write to a new output folder: the script skips clips that already exist.

## 5. Pass rule (fixed before any GPU run)

All must hold.

1. **Coverage:** 20 random frames per mic face; the whole ball is inside the mask in at least 19.
2. **No side effects:** on the four non-mic faces and the presenter, protected frames are identical to unprotected frames.
3. **New footage:** at least 5 mic clips and 10 non-mic clips not used for tuning, thresholds unchanged. Mic found in at least 4 of 5; no false blob on at least 9 of 10. (Needs new downloads: owner's approval.)
4. **Eye test:** at least 30 blind pairs, w7 against protected w7 on mic faces, sides shuffled. Protected picked at least 20 times, and at most 2 pairs flagged for a ghost, patch, broken wire or lopsided jaw.
5. **Sync:** pooled LSE-C of protected w7 is no more than 0.2 below w7 on the same windows.

Report warp recovery per mic face before and after, but do not require it to rise (see section 0).
