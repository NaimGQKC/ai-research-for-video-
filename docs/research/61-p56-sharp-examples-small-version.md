# P56. Sharper example frames, only where there are any

Written 2026-12-25, about 15:20, before any clip.

**Why not all 28 clips.** Doc 56 planned the 28 clips. Picking the examples first (no graphics card) shows that in 22 of 28 clips the new examples are less than 10 % sharper than the old ones, so nothing much can change there, while they are a little less open. Only 6 clips have examples at least 10 % sharper: presenter_1 (+35 %), presenter_3 (+19 %), en_omar_2 (+14 %), en_omar_3 (+11 %), presenter_2 (+11 %), en_william_2 (+10 %).

**So the rule itself changes:** keep `far`, switch to `sharp` only if the examples get at least 10 % sharper on average. The 10 % line was chosen after seeing the list of sharpness gains, before seeing any picture.

**Test, practice only:** these 6 clips with the small version (P54 package), only `ref_map` changes (checked by script), against the existing P54 clips, both pasted inside the face outline. 3 of the 6 were already used in P48 with 20 passes; 3 people; so no claim can come from it.

**Kept as the default if,** on the means: finest detail up by at least 0.03; opening at most 0.01 lower; LSE-C at most 0.3 lower; closed share at most 0.03 lower; stuck at most 0.03 and border at most 0.10 higher; no skin shift beyond 1.5 of 255 away from the footage; and whole frames of all 6 clips show no fault that the old examples do not have. Otherwise sharper examples are dropped for good.
A claim would need new people whose footage has clearly sharper examples, and blind pairs.

## Result (2026-12-25, 15:41): kept as the default, a small gain, no claim
6 clips, 3 people, sharper examples minus old ones, small version (`results/p56/`). First number: mean of the clips; second: mean of the people.
| | difference | limit | |
|---|---|---|---|
| finest detail | +0.030 / +0.040 | at least +0.03 | just met |
| opening | -0.006 / -0.009 | -0.01 | met; en_william_2 alone -0.022 |
| LSE-C | -0.02 / -0.05 | -0.3 | met |
| closed share | -0.012 / -0.006 | -0.03 | met; the presenter's three clips together -0.032 |
| stuck, border | -0.014, -0.017 | +0.03, +0.10 | met |
| skin | at most 0.85 of 255 | 1.5 | met; en_omar moves away from the footage (3.28 to 4.23) |

Whole frames of all 6 clips, three each: no fault that the old examples do not have; the collar of en_omar_2 is real in both.
**The gain comes from two clips** (en_william_2 +0.085, presenter_1 +0.072); the other four gain 0.001 to 0.012, although their examples were also 10 to 19 % sharper. With 6 clips every interval is wide. So: free, harmless as far as seen, rarely useful. Fast head movement still blurs in presenter_1.
