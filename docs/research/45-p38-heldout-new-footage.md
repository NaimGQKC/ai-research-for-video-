# 45 - P38: opening from our draft, the rest from LatentSync, on new footage (rules written 2026-12-24, before generating)
Arms: `new` = LatentSync 1.6, 20 passes from noise; before the last 55 % the drawn mouth opening of our draft (doc 41 `auto`) is put in at the same noise level (doc 44 `inner55`). `ls` = LatentSync alone. Same seed (1247), guidance 1.5, closed-mouth reference map, mask-only paste. Everything frozen.
Runs only if `inner55` passes its check in doc 44.
Clips, part 1: 20 unused 3 s windows (en_omar, en_william, en_kendra, presenter, 5 each; `p38_windows.py`, seed 38), each with the person's own voice from another moment. Part 2 (only if the owner allows the downloads): 6 windows each of 2 new people, giving 32 clips and 6 people.
These four people were used for tuning before; the windows and sounds were not. So part 1 tests new footage, not new people.

## Rules
1. Eye (decides): blind pairs, sides shuffled, one pair per window. `new` becomes the base if it wins a two-sided sign test at p < 0.05 with at least 10 decided pairs and the owner names a fault on the `new` side only in at most 15 % of pairs. Without a significant winner `ls` stays the base (simpler method).
2. Movement: mouth opening (90th percentile) `new` minus `ls`, 95 % interval (people, then clips) above 0.
3. Detail above the lips: `new` at least 95 % of `ls` on average.
4. Sync, supporting only: LSE-C difference, lower end above -0.30.
5. Reported: copying, flicker, share of closed frames, every number per person. No pooling that hides a person who gets worse.
Under 30 clips nothing is claimed beyond "on these clips". One rater, one seed.
