# P54. Everything that passed, together: 7 passes and the 1.27 GB file

Written 2026-12-25, 10:30, while the first practice clip was being made and before any of them was scored or looked at.

**Why.** The owner wants fewer gigabytes first, less time second, and lips that do not get worse. Practice (doc 57) left two savings standing: 8-bit weights (P53 `q8`) and 7 passes on NVIDIA's list with DPM-Solver++ (P50 `ays7`). Both are known tricks; no claim of newness. Losses can add up, so the pair is judged as one product against the **20-pass, 16-bit** version, not against each other.

**This is a test of a package, not of one change.** It says whether the package is good enough. If it fails, the parts are tested one by one.

**Loader.** `LS_SMALL=.../unet_q8.pt` reads the small file; the 5 GB file is not opened. Check: one P53 clip made again from the small file must be the same picture bit for bit.

## Practice: en_kendra_1, en_william_3, enph05hb, en_omar_2, same seed
Goes on if, on the means against **20 passes** (`p41_shift`), the package stays inside all limits: opening at most 0.01 lower, LSE-C at most 0.3 lower, fine and medium detail at most 0.05 lower, boil within 0.10, stuck at most 0.03 higher, border jump at most 0.10 higher, and stills show no new fault. These clips were used to choose the parts, so they support no claim.

## Stage 2, to be audited before any of its clips
- **Clips:** the 28 P41 clips (6 known people, 3 s). None of them was used to choose 7 passes or 8 bits. 20-pass and 10-pass runs exist.
- **Measures:** same script, limits and two intervals as P46 stage 2 with its amendment (`p46_held.py`), package minus 20 passes. Detail limit stays at the stricter -0.03 for "inside"; between -0.03 and -0.05 is reported as "a visible-size loss accepted for size".
- **Skin colour**, new, because it moved in P50: mean of the repainted area against the 20-pass clip per clip and channel, and the distance to the real footage on two cheek patches for both versions. Reported; a mean move of more than 3 of 255 away from the footage counts as outside.
- **Eye:** 12 blind pairs, 2 per person, package against 20 passes, seed 5400, "which looks more real, A, B or same". Dropped if 20 passes lead by 4 or more pairs or a glaring fault is named only in the package in 2 or more pairs. Best possible outcome: "no clear loss seen".
- **Time and memory:** 4 clips, 20-pass / package / package / 20-pass back to back, laptop kept awake, nothing else running. Then one 8 s clip with the program limited to 3.5 GB (`LS_CAP_GB=3.5`).
- Limits of the claim: one seed, 6 known people, 3 s clips, one graphics card.

## Note before stage 2 (2026-12-25, 10:45)
P48 showed a fault outside the face (a collar turned into skin) that no score saw. So for the package, whole finished frames of all practice clips and of one clip per person in stage 2 are looked at too, and the change outside the face outline is measured against the 20-pass version.
The first practice clips were made at 12 % processor speed (standby, see doc 57): their times are not used.
