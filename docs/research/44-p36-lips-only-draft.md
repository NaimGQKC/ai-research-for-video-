# 44 - P36: draft only around the lips (exploration, 2026-12-23)
Question: can LatentSync paint skin and beard from scratch while our draft still decides how far the mouth opens?
Method: LatentSync runs all 20 passes from noise. Before the last 7, the picture around the lips (hull of drawn and real lips, grown by 12 px of 512, soft edge) is swapped for our draft at the same noise level. Known trick: region-wise start strength (blended / differential diffusion). Same seed and settings as doc 43. Cost: as slow as LatentSync alone; quality comes first.
Practice clips: en_william_3, en_omar_2 (clear failures of `mix`), en_william_1, en_kendra_1. All four are now tuning clips.
Aims, written before the run: detail above the lips at least 90 % of `ls`; mouth opening at least 80 % of the way from `ls` to `mix`; no visible edge in stills.
If it works: held-out test on NEW footage windows (the originals are 3 to 4 minutes long; only 15 s of each was used), rules first.

## First two clips (the two clear failures of `mix`)
Detail share of real, above / below the lips: en_omar_2 `mix` 0.76 / 0.52, `ls` 0.90 / 0.75, lips-only 0.91 / 0.71. en_william_3 `mix` 0.47 / 0.53, `ls` 0.78 / 0.68, lips-only 0.62 / 0.69.
Stills: beard and moustache of en_omar are clean again, no stretched hairs. en_william keeps a soft step above the upper lip (80 % of `ls`, below the 90 % aim).
Added variant: draft enters earlier (last 0.55 of the passes), so more passes are left to blend the lip edge. Same two clips.

## All four practice clips, lips-only at 0.35
| mean of 4 | draft | `mix` | `ls` | lips-only |
|---|---|---|---|---|
| LSE-C | 4.78 | 6.10 | 6.44 | 6.52 |
| mouth opening, 90th percentile (real 0.208) | 0.144 | 0.137 | 0.143 | 0.144 |
| like the old mouth | 0.22 | 0.25 | 0.30 | 0.25 |
| lip flicker (real 0.90) | 1.00 | 1.05 | 0.92 | 0.96 |
| detail above the lips | - | 0.64 | 0.84 | 0.74 |
| detail below the lips | - | 0.67 | 0.76 | 0.75 |

- Detail aim (90 % of `ls` above the lips): met only on en_omar_2; the others are at 80 to 88 %. Below the lips: reached.
- Mouth opening depends on the person: en_kendra 0.148 against 0.088 for `ls`, en_omar 0.116 against 0.184. Our own draft barely opens en_omar's mouth (0.084, real 0.215), so there it takes movement away.
- Differences of this size on 4 tuning clips prove nothing.
Variants running: draft enters earlier (0.55); only the drawn mouth OPENING from the draft, so the lip outline is LatentSync's (0.35 and 0.55).

## Material for the held-out test (P38)
20 unused 3 s windows from the long originals (en_omar, en_william, en_kendra, presenter, 5 each), each with the person's own voice from another moment (`harness/product/seam/p38_windows.py`, seed 38). Checked by eye: no microphones, no cuts.
Possible new people (Wikimedia Commons, CC BY 3.0, not downloaded, owner's OK needed): "WIKITONGUES- Raphael speaking Twi.webm" (48 MB), "WIKITONGUES- Valentine speaking Igbo.webm" (75 MB).

## Variants on the two hard clips (en_william_3 / en_omar_2)
| | `ls` | lips 0.35 | lips 0.55 | opening 0.35 | opening 0.55 |
|---|---|---|---|---|---|
| detail above the lips | 0.78 / 0.90 | 0.62 / 0.91 | 0.65 / 0.92 | 0.74 / 0.90 | 0.76 / 0.90 |
| detail below | 0.68 / 0.75 | 0.69 / 0.71 | 0.68 / 0.68 | 0.68 / 0.74 | 0.68 / 0.74 |
| LSE-C | 4.32 / 7.80 | 4.60 / 6.23 | 4.79 / 7.12 | 4.49 / 7.56 | 5.00 / 7.84 |
| mouth opening (real 0.303 / 0.215) | 0.174 / 0.184 | 0.178 / 0.116 | 0.176 / 0.115 | 0.168 / 0.163 | 0.170 / 0.170 |
| like the old mouth | 0.54 / 0.12 | 0.38 / 0.20 | 0.46 / 0.16 | 0.48 / 0.02 | 0.51 / 0.01 |

"Opening" = only the hull of the drawn inner lips, grown by 10 px of 512, comes from the draft. Stills: no soft step above the upper lip, moustache and beard as in `ls`.
Candidate: **opening 0.55** (`inner55`). It has no more opening than `ls` on these two clips, so its use depends on people where `ls` stays too closed.
Check before the held-out test (en_kendra_1, enph05hb, en_william_1; aims written before the run): mean opening at least 0.01 above `ls`, and detail above the lips at least 90 % of `ls`. If it misses the first aim it is just a more complicated `ls` and is dropped.

## Gate result (2026-12-24): NOT passed, `inner55` is dropped
Opening against `ls` on the 5 practice clips: +0.014, +0.009, -0.003, -0.004, -0.014, mean +0.0004 (needed +0.01). Detail above the lips 0.98 to 1.01 of `ls`. LSE-C is higher on 5 of 5 (mean +0.39), which was not the aim and favours this kind of model.
Reading: with 11 passes left, LatentSync pulls the opening back to its own idea. With fewer passes left the opening stays, but so does the draft's smudge. Mixing the two pictures trades one fault for the other.
