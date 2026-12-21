# H4 - Code audit of the jaw warp (P21 / P22), 2026-12-21, written 23:50

Code audited: `harness/product/tight_batch.py`. It changed during the audit (commits 4d7beb7, 88f3048). **P21 ran the old version** (generation started 22:57). **P22 will run the new one**; it had not started at 23:48 (waits on "P21 ALL DONE"). Line numbers are for 88f3048.

Run-checks: CPU only, on source frames, cached landmarks, the P21 videos, and DWPose re-run for sentence enre10hb (75 frames). The re-run uses the pasted "official" video (640 px) as a stand-in for the generator crop, so pixel values for generated landmarks are approximate. Scripts are in the session scratchpad.

## Verdicts

| arm | verdict | main reason |
|---|---|---|
| official, m7, j7 | OK | no warp |
| w7 as run in P21 | **INVALID** as a test of "jaw follows generated jaw" | warp is mostly a fixed detector error |
| w7 in P22 | **FIX** | same error; window bug |
| x7 (P22) | **FIX** | size now matched; inherits both bugs |
| e7 (P22) | **FIX** | geometry and lip coverage differ from w7 |

## Finding 1 (critical): the two landmark sets come from differently framed images
`real_lm` comes from DWPose on the full 1080p frame (lines 38-42). The "generated" landmarks come from DWPose on the bare 256 px face crop (`gen_lm`, lines 75-77). `jaw_disp` (54-57) subtracts them; the nose correction removes only a shift.

**Verified by running:** on the SAME real face, crop-framed minus full-frame landmarks, after nose removal, differ vertically by +27, +17, +8, +18, +29 px at jaw points 4, 6, 8, 10, 12. So the warp pushes the jaw sides down and squeezes them sideways regardless of audio.
- New code, w/x: fixed (time-mean) displacement 12.9 px against 4.5 px RMS that varies. Mean dy at points 4/8/12 = -22/+2/-22 (negative = pushed down); dx = -12/-4/+7. 17% of point-frames sit at the clamp.
- P21 videos, optical flow m7 to w7, three sentences: jaw sides move down about 9-10 px on average, chin about 0.
- With the error cancelled: fixed part 6.1 px, varying 3.4, clamped 2%. The rest is the real generated-versus-driver difference.

Patch (before line 129; use `cal` for `tg` in w/x and for `rel`; keep raw `glms` for the mouth mask):
```python
r68 = [gen_lm(cv2.resize(frames[S+i][b[1]:b[3], b[0]:b[2]], (256, 256), interpolation=cv2.INTER_LANCZOS4), b) for i, b in enumerate(boxes)]
cal = [real_lm[S+i] + (glms[i] - r68[i]) for i in range(N)]   # generated shape in the real detector's coordinates
```

## Finding 2 (serious): the edge feather kills the chin when it is low in the frame
Line 68 clips the region to the frame; line 72 still fades the field over that clipped edge. The chin sits at y 969-1052 in the first 75 frames of a 1080 px frame.
**Verified by running:** frame 10, asked for 15 px at the chin target, got 2.6 (frame 30: 15.0). The weight at chin+10 px is below 0.9 in 29% of frames. With the patch below, frame 10 gives 14.9.
```python
H0, W0 = ori.shape[:2]
x2, y2 = np.minimum((rl[J].max(0) + 60*s).astype(int), [W0, H0])
w = np.zeros((y2-y1, x2-x1), np.float32); e = int(20*s)+1
w[(e if y1 > 0 else 0):(w.shape[0]-(e if y2 < H0 else 0)), (e if x1 > 0 else 0):(w.shape[1]-(e if x2 < W0 else 0))] = 1
w = cv2.GaussianBlur(w, (0, 0), e/2.0, borderType=cv2.BORDER_REPLICATE)[..., None]
```

## Finding 3 (visible artefacts): background, collar and mouth corners move
**Verified by running:** for a 27 px chin drop, background 40 px outside the jaw moves about 21 px and the mouth corners about 10 px. In the m7/w7 difference image (3 frames, enre10hb) the bookshelf and shirt collar move; in one frame the mouth corners show extra creases. P21's pass rule forbids artefacts. No folding (minimum Jacobian 0.46); side edges of the region move under 2 px.
Patch, untested (after line 73):
```python
reg = np.zeros(ori.shape[:2], np.uint8)
cv2.fillConvexPoly(reg, cv2.convexHull(rlm[list(range(2,15))+list(range(27,36))].astype(np.int32)), 1)
reg = cv2.dilate(reg, np.ones((int(60*s)|1,)*2, np.uint8))
F = F * cv2.GaussianBlur(reg.astype(np.float32), (0, 0), 10*s)[y1:y2, x1:x2][..., None]
```

## Finding 4: w, x and e are not comparable enough
- **e has no sideways movement** (line 79 sets only y); w and x carry -12/+7 px of fixed sideways error. e's mean and spread come from the biased generated landmarks (line 136), so its fixed vertical part roughly matches w. Finding 1's patch fixes the source; also project all three arms onto one face axis:
```python
a_ = rlm[42:48].mean(0) - rlm[36:42].mean(0); u = np.array([-a_[1], a_[0]]) / np.linalg.norm(a_)
disp = (disp @ u)[:, None] * u      # in jaw_warp, for w, x and e alike
```
- **Lower lip leaves the pasted mouth.** Points 55-59 are warped, but the mask (line 89) uses the unmoved lip and the generated lip. Fraction of frames with a moved lip point outside the mask (<0.5): w 1%, x 19%, e 21%. A double lip in x/e would lower their SyncNet score for reasons other than timing, flattering w. Patch:
```python
moved = rlm[48:68].astype(np.float64).copy()
if disp is not None: moved[7:12] -= disp[9:]
hm = np.maximum(hm, hull(moved - sh, rshape, grow))
```
This only widens the mask; the pasted mouth is still mistimed against the moved lip in x/e, so check by eye.

## Effect on the P22 rules (as the code stands)
- Rule 1 (w-x >= 0.3): x is now a sound timing control (same size, shifted 37 frames), but only the 4.5 px varying part differs, under a 12.9 px fixed distortion. A null result would not show that timing is irrelevant.
- Rule 3 (x >= 0.5): a high x could come from the fixed widening, not "any motion".
- Rule 2 (e vs w): sideways geometry and lip coverage differ.

## Checks that passed
- **Sign/direction** (running): `out(p) = ori(p + F(p))` moves real pixels toward the target; lower-lip tracking followed +15 and -12 px exactly. The new code places control points at `real - disp`, consistent with the nose correction.
- **State leakage** (reading): none. Old code made `states` per sentence and arm; new code has no state.
- **Smoothing** (old: running; new: reading): P21's 0.5/0.5 running average lagged the jaw about one frame behind the mouth patch (step response 7.5, 11.3, 13.1 of 15). The new centred filter (lines 58-59) has no lag. P21 w7 and P22 w7 are therefore different methods.
- **Envelope alignment** (reading): hop = 640 samples = one frame at 25 fps, frame i covers its own 40 ms, audio and video both start at 0. Per-clip mean/SD with z clipped to +/-2 is reasonable; neutral = mean generated opening.
- **Box use** (reading): new x reuses finished displacements, so the old "other frame's landmarks in the current box" problem is gone.

## Smaller points
- The P22 amendment promises LSE-D, plateau and mean displacement per arm. `p21_p22_analyze.py` reports only LSE-C (lines 11-12) and `disps` is never saved. Add `np.savez(os.path.join(a.out, f"disp_{r['id']}.npz"), **disps)` after line 139 before generating.
- Chin-detail >= 0.75 says little for w7: fixed boxes (lines 98-102) see shifted content. P21 medians (23 sentences) for w7: mouth 0.218, chin 1.02, cheek 0.81 (m7: 0.198, 0.99, 1.00).
- After a restart, `details.csv` holds only newly processed sentences (lines 111, 149).

## Recommendation
Patch findings 1 and 2 (ideally 3 and 4) before P22 generates, and write a dated amendment saying it was made after P21's generation (and after its scores, if seen). Do not report P21's w7 number as evidence for or against jaw-following.
