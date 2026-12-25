# P46. Do fewer repainting passes give the same picture?

Written 2026-12-25, about 00:20, before any clip.

**Why.** 40 passes give nearly the same picture as 20 (doc 52). If 10 or 14 do too, a clip costs about half or two thirds of the time, for free. Known idea: few-step sampling. Earlier (LatentSync 1.5, round 1) 5 steps kept the sync score; for 1.6 with the open-mouth example and moving borders this is untested.

**One change:** number of passes, 10 or 14 against 20 (`shift` runs, exist). Same seed. With 10 passes the four border positions are used 2 to 3 times instead of 5.

**Practice:** en_kendra_1, en_william_3, enph05hb, en_omar_2. An arm goes on if, on the means against `shift`: opening at most 0.01 lower, LSE-C at most 0.3 lower, fine and medium detail at most 0.03 lower, boil within 0.10, extra jump at block borders (`p41_practice.py`) at most 0.10 higher, stills without a new fault. If both pass, 10 is taken.
**Then,** after a design audit: the 28 P41 clips (known people, fewer than 30: weak evidence) and a blind eye test. "Same quality" may only be said as "no difference found", with the size of difference the test could have seen.

## Practice result (2026-12-25, 01:05): both go on, 10 is taken
| 4 clips | 20 passes | 14 | 10 | limit for 10 |
|---|---|---|---|---|
| lip opening | 0.169 | 0.170 | 0.164 | 0.159 |
| LSE-C | 7.71 | 7.72 | 7.67 | 7.41 |
| finest / medium detail | 0.778 / 0.896 | 0.772 / 0.890 | 0.767 / 0.885 | 0.748 / 0.866 |
| boil | 0.683 | 0.683 | 0.686 | within 0.10 |
| extra jump at block borders | -0.10 | -0.04 | -0.01 | 0.00 |
| whole run, seconds | 387 | 358 | 236 | |

The border number of 10 passes is 0.09 worse, just inside the limit of 0.10. Stills of all three look the same (enph05hb and en_omar_2 looked at by me). Time: 39 % less for the whole run, not half; the runs were made hours apart and clock speed varies (14 passes should be faster than it was), so the count of model calls is the steadier measure: 57 against about 115.

## Stage 2, rules written before any of its clips (design to be audited first)
- **Clips:** the 28 P41 clips (6 known people, 3 s). `shift` runs with 20 passes exist; new runs `p46_st10_n38_*`, same settings except `steps` 10 (`p31/p46h.json`, checked by script).
- **Measures, 10 minus 20, paired:** opening, LSE-C, finest and medium detail, boil, border jump. Mean with a 95 % bootstrap interval that draws people first, then their clips.
- **"No loss found"** only if the bad end of the interval stays inside: opening -0.01, LSE-C -0.3, detail -0.03, boil +0.10, border jump +0.10. If a mean is inside but its interval is not: "undecided". If a mean is outside: 10 passes dropped, 14 may be tried.
- **Eye:** 12 blind pairs, 2 per person, seed 4600, question "which looks more real, A, B or same". This cannot prove sameness: with 12 pairs it can only catch a clear loss. If 20 passes are chosen in 9 or more of 12, 10 is dropped whatever the numbers say.
- **Time:** 4 clips run again back to back, 20 / 10 / 10 / 20, clock and temperature logged; only this gives the speed claim.
- Known people and fewer than 30 clips: weak evidence. No claim for new faces, long clips or fast head movement.
