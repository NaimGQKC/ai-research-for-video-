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

## Amendment 1 (2026-12-25, 01:20), after an independent design audit (GO WITH CHANGES), before any of the 28 clips
1. **Border measure changed after the practice run, because it looked at the wrong frames.** The second-to-last pass seems to decide where a border shows: offset 4 with 20 passes, offset 0 with 10. The score only looked at offset 0. Recomputed on the practice clips, 10 minus 20: +0.09 at offset 0, -0.11 at 4, 0.00 at 8, -0.01 at 12: a border that moved, not more jumping. New measure: mean gap over offsets 0, 4, 8, 12, limit +0.10; all 16 offsets are reported, deciding nothing.
2. **Eye rule:** 10 is dropped if 20 leads by 4 or more pairs, or if the owner names a glaring fault only in 10 in 2 or more pairs. The best this test can say is "no clear loss seen".
3. Boil within 0.10 either way; stuck at most +0.03.
4. Also a t-interval on the 6 person means and every person's value; if the two intervals disagree about a limit: "undecided". Clips weigh the same way in mean and interval (mean of person means).
5. Scoring script written and tested with 20 against 20 (must give 0) before the new clips are scored; both arms scored fresh.
6. Eye pairs made new from `raw.npz` with the same settings on both sides.
7. Time: 4 clips, each 20 / 10 / 10 / 20 under new names, one warm-up run thrown away; seconds per run and per model call.
8. Reproducibility: one P41 clip is made again with 20 passes; mean difference must be below 0.05 of 255.
9. Limits of the claim: one run, one seed, 6 known people, 3 s clips. With 10 passes the first pass also starts at a slightly lower noise level (t 901 instead of 951), and the border positions are used 3, 3, 2, 2 times.

## Stage 2 results
**Repeat run:** the clip made again with 20 passes is the same file bit for bit, so differences between arms come from the arm, not from chance.

**Time** (4 clips, 20 / 10 / 10 / 20 back to back, 3 s clips, person prepared, new 2-second guard, RTX 2080 Super):
| | 20 passes | 10 passes |
|---|---|---|
| whole run, mean | 422 s | 231 s |
| network calls | 115 | 57 |
| seconds per call, range | 3.17 to 3.43 | 3.05 to 3.45 |
| memory held | 4.33 GB | 4.33 GB |

**45 % less time** (44 to 46 % on each of the four clips). This replaces the 39 % of the practice runs, which were made hours apart. The card sat at about 86 C and paused often, so the 45 % is for this heat-limited card.

**Quality, 28 clips of 6 people, 10 minus 20** (numbers and every person: `results/p46/verdict.txt`)
| | 20 | 10 | difference | 95 % interval, people | t-interval | limit | |
|---|---|---|---|---|---|---|---|
| lip opening | 0.211 | 0.205 | -0.006 | -0.009 to -0.003 | -0.008 to -0.004 | -0.01 | inside |
| LSE-C | 6.50 | 6.45 | -0.04 | -0.15 to +0.06 | -0.15 to +0.06 | -0.3 | inside |
| finest detail | 0.703 | 0.694 | -0.010 | -0.014 to -0.004 | -0.016 to -0.003 | -0.03 | inside |
| medium detail | 0.859 | 0.851 | -0.008 | -0.014 to -0.001 | -0.017 to +0.002 | -0.03 | inside |
| boil | 0.750 | 0.758 | +0.008 | +0.004 to +0.012 | +0.005 to +0.011 | 0.10 | inside |
| stuck (24 clips) | 0.036 | 0.038 | +0.002 | -0.005 to +0.011 | -0.006 to +0.010 | +0.03 | inside |
| border jump | 0.050 | 0.057 | +0.008 | -0.003 to +0.019 | -0.000 to +0.016 | +0.10 | inside |

**Reading (corrected after the audit below; the first version said "no loss found"):** small, consistent loss in lip opening (about 3 %, lower in 22 of 28 clips and in all 6 people) and finest detail (about 1.4 %, 25 of 28 clips, 5 of 6 people), slightly more boil (21 of 28). All inside the limits set beforehand. Weak evidence: one seed, 6 known people, 3 s clips, and the limits themselves were never checked against the eye.

**Border by offset:** the average hides a move. At offset 0, the measure used before Amendment 1, 10 passes are **0.147 worse** (t-interval 0.086 to 0.207), outside the old limit of 0.10; at offset 4 they are 0.114 better. The worst offset is unchanged (+0.003) and the three biggest jumps are a little smaller (-0.078). So the border moved; it did not grow. The measure was changed before these clips were made.
**Also scored, no limit set:** gloss -0.016 and skin detail -0.006, both slightly lower with 10 passes.

**Changed after seeing the data (one thing):** "stuck" only looks at frames in which the skin moves. 4 clips (3 of en_kendra, 1 of en_william) have none, in both arms, and the script stopped there. They are now left out of that one measure; en_kendra has no value for it.
**Stills** of 4 clips looked at by me: no difference I can name.
**Eye:** 12 blind pairs sent 05:18, answers open. Until then no claim.

**Result audit** (independent, 2026-12-25): holds with changes. Only `steps` and the name differ in all 28 pairs; means, intervals and the 45 % were recomputed and agree; leaving out the "stuck" clips touches nothing else. Its wording changes and the border and gloss numbers are included above. Not checked by it: the eye test, and the lip and sync scores from the videos themselves.

## Added later (2026-12-25, 10:45): the stricter P54 measures on the same 28 clips
Run as a reference before any P54 package score was seen (`results/p46/extra_measures.txt`). Not part of P46's own rules.
- Closed share 0.088 / 0.090 and distance of the opening to the footage 0.042 / 0.046: fine.
- **Worst border position:** averaged over clips and people first, it rises from 0.133 (offset 0) to **0.280** (offset 0), +0.147, over the P54 limit of 0.10. The sentence above, "the worst offset is unchanged (+0.003)", took the worst position of each clip separately. Both are true; the first is what a viewer meets if the jump keeps coming at the same moment in every clip. "The border moved; it did not grow" is therefore too kind: at offset 0 it did grow.
- **Skin:** tw_raphael's lower face is 1.7 / 1.3 / 1.1 of 255 lighter and a little further from the footage (2.37 to 2.80), over the P54 limit of 1.5. The other five are below 1.1.
- So 10 passes would fail the P54 rules in two places. The P54 limits stay as they are.
