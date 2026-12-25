# P60. The new default on the other faces: 10 passes with the small file

Written 2026-12-25, 17:45, before any of its clips.

**Why.** 10 passes + 1.27 GB 8-bit file became the default on one answer about one clip (doc 62). The pair has never been run on other people. P46 checked 10 passes with the 16-bit file, P54 checked 7 passes with the 8-bit file.
**Run:** the 28 P41 clips, settings of `p46_st10_*` (10 passes, same seed), only the weights file changes. Names `p60_c10q8_*`.
**Measures and limits:** exactly those of P54 stage 2 with its Amendment 1 (doc 59), against the same 20-pass 16-bit runs. Any mean outside: not the default. Also reported without a limit: against `p46_st10` (what the small file alone does) and against the 7-pass package.
**Look:** whole frames of one clip per person before the scores are read. No new blind pairs: the owner found such pairs too alike to judge.
**No separate design audit:** the design is the twice-audited one of P46 and P54 with nothing new in it. Limits stay: one seed, 6 known people, 3 s clips, this set used for the fourth time, so weak evidence and no claim for new faces.

## State (2026-12-25, 19:40): clips made, NOT yet looked at or scored
All 28 run folders exist (`runs/p60_c10q8_n38_*`). Run time per clip from the log (28 entries, cooling pauses included, my other work on the processor not excluded, so no time claim): 202.9 to 293.7 s, middle 237.2 s.
Next, in this order: (1) whole frames of one clip per person against the 20-pass version; (2) scores with `p46_held.py` and `p54_extra.py` and the P54 limits, base `p41_shift`; (3) the same against `p46_st10` and the 7-pass package, without limits; (4) result audit; (5) report, journal, ledger (P57 to P60 are missing there).

## Whole frames (2026-12-25, 20:35), before the scores were read
One clip per person (en_kendra 1, en_omar 0, en_william 1, ig_valentine 3, presenter 0, tw_raphael 0), three frames each, footage / 20 passes 16-bit / 10 passes 8-bit, face-outline paste. No fault seen in the 18 frames that is not in the 20-pass version too; outside the outline the pictures are the same (difference 0.000). In a few frames the mouth is open slightly differently. Shown at 620 pixels wide, so fine softness cannot be judged from these sheets. Stills only.

## Result (2026-12-25, 21:10): two values outside, 10 passes are NOT the default
28 clips, 6 known people, 10 passes + 8-bit file minus 20 passes + 16-bit (`results/p60/verdict.txt`, `extra.txt`).
| | 20 passes | 10 + 8-bit | difference | limit | outcome |
|---|---|---|---|---|---|
| lip opening (footage 0.244) | 0.211 | 0.204 | -0.007 (-0.011 to -0.003) | -0.01 | **undecided** |
| opening, distance to footage | 0.042 | 0.046 | +0.004 | +0.01 | inside |
| closed share | 0.088 | 0.090 | +0.002 | -0.03 | inside |
| LSE-C | 6.50 | 6.48 | -0.02 | -0.3 | inside |
| finest / medium detail | 0.703 / 0.859 | 0.691 / 0.848 | -0.012 / -0.010 | -0.03 | inside |
| boil / stuck | 0.750 / 0.036 | 0.757 / 0.024 | +0.007 / -0.012 | 0.10 / +0.03 | inside |
| border, average | 0.050 | 0.057 | +0.008 | +0.10 | inside |
| border, worst of 0/4/8/12 | 0.133 | 0.279 | **+0.146** | +0.10 | **OUTSIDE** |
| skin, largest person mean | | tw_raphael +1.54 of 255, further from the footage | | 1.5 | **OUTSIDE** (by 0.04) |

**Cause, checked afterwards: the number of passes, not the file.** 10 passes with the 16-bit file give the same jump (0.280) and the same person outside (+1.68). P46 did not report it because its border rule averaged the four positions; the stricter worst-position rule came with P54.
**Reading:** the jump sits at position 0 in all 6 people and falls at position 4 (0.09 to -0.02). As P46 already noted, the border moves to the place used by the second-to-last pass. In sum there is hardly more jumping, but it is gathered in one place. Whether anyone sees it is not known; the owner did not name it on their own clip.
**Decision by the rule set beforehand:** 10 passes are out; the default goes back to the **7-pass package of P54** (same clips, same rules, every mean inside, "stuck" undecided, 12 blind pairs, audited). It is also about a quarter faster. This overrules P58, where the owner put 7 passes last on one clip ("extremely similar", "nothing major"). So the 7-pass version keeps one open mark: an odd lip moment seen once by the owner, not found by me.
Against the 7-pass package directly: lips open less with 10 (0.204 against 0.219, footage 0.244) and the finest detail is not higher (0.691 against 0.704). Nothing measured speaks for the three extra passes.
**No independent result audit:** nothing is claimed for the 10-pass version and the default goes back to an audited one. An audit is needed before this table is used in a paper. Limits as in the plan: one seed, known people, 3 s, fourth use of this set.
My own mistake: three heavy checks at once ran out of memory; repeated one after another, those are the values used.
