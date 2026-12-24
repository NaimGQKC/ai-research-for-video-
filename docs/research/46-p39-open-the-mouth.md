# 46 - P39: make LatentSync itself open the mouth more (exploration, 2026-12-24)
Problem: on the 5 practice clips LatentSync opens to 0.134 on average (90th percentile), the real people to 0.211. The owner sees it as "lips not open", "not really talking".
- `early`: guidance (how hard it follows the sound) 3.0 in the passes above t = 501, 1.5 afterwards. Idea: early passes decide movement, late passes decide texture, and ghost lips came from high guidance (doc 39). Changing guidance over the passes is a known trick in picture models.
- `open`: the example frame shows the person's own OPEN mouth (widest 20 % of frames, nearest in time) instead of a closed one. Risk: copying that mouth.
- `both`.
Same 5 practice clips, seed and other settings as `ls`; one run each.
Aims, written before the run (means over 5 clips): opening at least +0.02 above `ls`; detail above the lips at least 95 % of `ls`; similarity to the old mouth at most +0.10; flicker at most 1.15 times `ls`; no ghost lips or new glaring fault in stills. Five clips can only pick a candidate, not prove anything.

## Result (2026-12-24; 5 practice clips, one run each)
| mean | opening | detail vs `ls` | flicker vs `ls` | copying vs `ls` | LSE-C |
|---|---|---|---|---|---|
| real | 0.211 | | | | |
| `ls` | 0.134 | 1 | 1 | 0 | 6.96 |
| `early` | 0.166 | 1.02 | 1.16 (missed 1.15) | -0.039 | 7.62 |
| `open` | 0.185 | 1.05 | 1.00 | +0.023 | 7.32 |
| `both` | 0.218 | 1.08 | 1.19 (missed) | -0.066 | 7.75 |
Owner, blind, `open` against `ls`: open 3 (one "much better", one slight), ls 1, same 1 (`results/round3/p39_eye_answers.csv`). Far too few to prove anything. Both dark-skinned faces: "massive improvement", "amazing quality for precisely this edge case".
Faults named on `open`: enph05hb, "weird closing" at the end: from frame 64 on the lips stay slightly parted with bits of teeth, where `ls` closes them. en_william_3: words feel late; the sync score's offset is +1 frame, the same as for `ls`, so it finds no extra delay.
Next idea (not tested): choose the example by loudness, an open mouth while there is speech and a closed one in pauses.
