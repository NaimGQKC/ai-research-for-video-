# P70: can a free add-on cut the passes?  (27 December 2026, written before the run)

**Idea.** The lip network was built on Stable Diffusion 1.5. For that picture model a free add-on exists (LCM-LoRA, licence OpenRAIL++, 134 MB) that lets it work in about 4 passes. We melt it into our lip network. The sound layers are left out because their sizes do not fit. No training. Our notes called this a long shot (`lit/K1`, section 6).

**What could be won.** 4 passes instead of 7 = 8 network runs per picture block instead of 14, about 40 % less network work, on the laptop and on a server.

**Practice (4 known clips).** Same clips, seed, sound guidance 1.5, solver and 8-bit file form:
- A: 7 passes, no add-on (exists, `p54_c7q8`)
- B: 4 passes, no add-on (control: maybe 4 passes are simply enough)
- C: 4 passes with the add-on
- D: 4 passes with the add-on, no sound guidance (4 runs instead of 14), one clip only

**Goes on to 28 clips only if** C is better than B and, against A, loses at most 0.05 finest detail, 0.3 sync score and 0.01 mouth opening on the average of the 4, and the stills show no blur. If B already passes, B goes on instead. Otherwise closed, no tuning of the add-on strength beyond one second try at half strength.

# Practice result (27 December, 20:57; 4 clips, no claim)
| | finest detail | medium detail | boil | opening | closed share | sync (LSE-C) |
|---|---|---|---|---|---|---|
| A: 7 passes | 0.775 | 0.901 | 0.700 | 0.174 | 0.160 | 7.73 |
| B: 4 passes, nothing added | 0.767 | 0.895 | 0.705 | 0.176 | 0.160 | 7.69 |
| C: 4 passes with the add-on | 0.765 | 0.894 | 0.713 | 0.177 | 0.170 | 7.68 |

**The add-on does nothing useful.** C is not better than B, so by the rule it is closed. What we learned instead: 4 passes alone seem enough, inside every limit. D (no sound guidance) was made for one clip and not scored.

# Amendment 1, written before the next run
**Test:** B on the 28 clips of P54 (6 people) against `p54_c7q8_*`: same seed, sound, face finder (InsightFace), reference frames, 8-bit file; only the pass plan changes (999, 645, 343, 24). Limits of P54: opening at most 0.01 lower; closed share at most 0.03 lower; LSE-C at most 0.3 lower; finest and medium detail at most 0.05 lower; boil within 0.10; all on the mean of the people. Inside all: one full-size video of the owner, 7 against 4 passes, goes to their eye, which decides. Outside one: 7 passes stay.
**Practice next to it:** 3 passes (plan from the same formula) on the 4 practice clips. Goes on only if inside the same limits.
Weak points: 28 clips, one seed; averages can hide one bad moment, so the worst clip is looked at.

# Result of Amendment 1: 4 passes pass
28 clips, 6 people, paired (`results/p70_passes.txt`): opening +0.001, closed -0.003, LSE-C -0.07 (95 % -0.17 to +0.03), finest detail -0.002, medium -0.002, boil +0.024. All inside, for each of the six people as well. Small but steady: boil rises by 0.02 for everyone (limit 0.10). Worst single clip: presenter_3, LSE-C -0.71.
Network calls 23 instead of 40 on a 3 s clip; network time on the hot laptop 83 s against 124 and 140 s. For the 26 s video: 85 calls instead of 149 (calculated).

**3 passes, practice (4 clips):** LSE-C 7.64 against 7.73, opening -0.005, boil +0.055, all inside the limits but every number a little worse than with 4. Not followed for now: the extra saving is 21 calls of 85, and 4 passes have to convince the owner first.

Next: one finished video of the owner with 4 passes (`social/v12f4`) next to the one with 7 (`social/v12f`). Their eye decides; until then 7 passes stay the default.

**The owner's video with 4 passes** (`social/v12f4`): sync 7.29 against 7.35, offset +1 both; mean difference of the drawn faces 1.8 of 255, 3.6 in the worst frame; the eight most different frames looked at, no new fault. Network 389 s instead of 584 s on the hot laptop, whole lip step 551 s instead of 731 s. Sent on 28 December; the owner's answer is open.

**The owner's eye (28 December):** "the 4 passes instead of 7, it looked fine". So **4 passes are the default** in `lips.py` from now on (7 before): plan 999, 645, 343, 24.
