# P55. Why do beard and skin go soft?

Written 2026-12-25, about 14:55, before the diagnostic was run.

**Known.** In the 8 s clip (P54) the original with 20 passes is just as soft as the package (0.839 against 0.837 of the footage's sharpness), so the saving is not the cause. The worst frames are those where the head is turned or close. Sharper example frames (P48) helped one clip a little.

**Guess.** The model copies skin texture from the example frame. If the head in the example stands differently, it cannot copy and paints something soft.

**Diagnostic, no graphics card:** `harness/eval/p55_why_soft.py` on the 28 existing 20-pass clips. For each frame: detail of the made skin against the footage, and how far the head position is from the example's.
**The guess survives** if, inside the clips and with the frame's own sharpness and the example's sharpness held fixed, more distance goes with less detail: person medians below -0.2 on average and negative in at least 5 of 6 people, in the medium band. Otherwise it is dropped and no clip is made for it.
**If it survives:** a new way to choose examples (`pose`: among the widest-open 40 %, the one with the nearest head position, at least 15 frames away), tried on the 8 s clip and the practice clips first. A correlation is not a cause; only that test can show it.

## Result (2026-12-25, about 15:00): the guess is dropped
28 clips, 6 people (`results/p55/why_soft.txt`). Head distance against skin detail inside the clips, person medians averaged: **-0.04** in the medium band (needed below -0.2; negative in 4 of 6 people, needed 5) and -0.06 in the finest. Frames with the example near or far in head position differ by 0.01 in detail. No `pose` arm is made.
- Weak hints only, not tested for: a sharper example goes with a little more detail (+0.15 medium), faster movement with a little less (-0.09).
- One clip stands apart: presenter_1, the owner's most criticised one, has by far the largest head distance (40 px against 4 to 24) and the least detail (0.65). One clip proves nothing, but a very large turn may still matter.
- The finest detail differs far more between people (0.6 to 0.9) than inside a clip. People filmed in sharper footage seem to lose more; not tested.
