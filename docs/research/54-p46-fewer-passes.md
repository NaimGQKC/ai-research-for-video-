# P46. Do fewer repainting passes give the same picture?

Written 2026-12-25, about 00:20, before any clip.

**Why.** 40 passes give nearly the same picture as 20 (doc 52). If 10 or 14 do too, a clip costs about half or two thirds of the time, for free. Known idea: few-step sampling. Earlier (LatentSync 1.5, round 1) 5 steps kept the sync score; for 1.6 with the open-mouth example and moving borders this is untested.

**One change:** number of passes, 10 or 14 against 20 (`shift` runs, exist). Same seed. With 10 passes the four border positions are used 2 to 3 times instead of 5.

**Practice:** en_kendra_1, en_william_3, enph05hb, en_omar_2. An arm goes on if, on the means against `shift`: opening at most 0.01 lower, LSE-C at most 0.3 lower, fine and medium detail at most 0.03 lower, boil within 0.10, extra jump at block borders (`p41_practice.py`) at most 0.10 higher, stills without a new fault. If both pass, 10 is taken.
**Then,** after a design audit: the 28 P41 clips (known people, fewer than 30: weak evidence) and a blind eye test. "Same quality" may only be said as "no difference found", with the size of difference the test could have seen.
