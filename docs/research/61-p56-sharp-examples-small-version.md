# P56. Sharper example frames, only where there are any

Written 2026-12-25, about 15:20, before any clip.

**Why not all 28 clips.** Doc 56 planned the 28 clips. Picking the examples first (no graphics card) shows that in 22 of 28 clips the new examples are less than 10 % sharper than the old ones, so nothing much can change there, while they are a little less open. Only 6 clips have examples at least 10 % sharper: presenter_1 (+35 %), presenter_3 (+19 %), en_omar_2 (+14 %), en_omar_3 (+11 %), presenter_2 (+11 %), en_william_2 (+10 %).

**So the rule itself changes:** keep `far`, switch to `sharp` only if the examples get at least 10 % sharper on average. The 10 % line was chosen after seeing the list of sharpness gains, before seeing any picture.

**Test, practice only:** these 6 clips with the small version (P54 package), only `ref_map` changes (checked by script), against the existing P54 clips, both pasted inside the face outline. 3 of the 6 were already used in P48 with 20 passes; 3 people; so no claim can come from it.

**Kept as the default if,** on the means: finest detail up by at least 0.03; opening at most 0.01 lower; LSE-C at most 0.3 lower; closed share at most 0.03 lower; stuck at most 0.03 and border at most 0.10 higher; no skin shift beyond 1.5 of 255 away from the footage; and whole frames of all 6 clips show no fault that the old examples do not have. Otherwise sharper examples are dropped for good.
A claim would need new people whose footage has clearly sharper examples, and blind pairs.
