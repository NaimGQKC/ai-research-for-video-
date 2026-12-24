# 48 - P41: sudden flickers and the borders between blocks (aims written 2026-12-24, about 12:00, before generating)
## Why
Owner, rating part 1 of P40: the remaining reason to reject a clip is a sudden flicker or patch of blur ("weird diffusion") and a twitch of the mouth.
LatentSync makes a clip in blocks of 16 frames (0.64 s) that do not see each other.
Looked back at the 60 runs of P40 (`harness/eval/p41_seams.py`: change of the lower face from one frame to the next, minus the real face's own change, divided by the clip's median change):
| | at a border | elsewhere | sharpness jump at a border | elsewhere |
|---|---|---|---|---|
| `ls` | +0.29 | -0.57 | 0.049 | 0.033 |
| `far` | +0.44 | -0.55 | 0.062 | 0.033 |

Of the three biggest jumps of each clip, 34 % (`ls`) and 32 % (`far`) sit on a border; chance is 5 %. A jump of the example frame has little effect (-0.45 against -0.57). About two thirds of the biggest jumps are NOT on a border (for instance frames 19 to 23 of n38_tw_raphael_4), so this fix cannot remove all of them.

## The trick (known, borrowed)
Long-video methods run the whole clip together and either move the block borders at every pass (shifted windows) or let blocks overlap and average them. The wrapper had neither.
- `shift`: borders move by 0, 8, 4, 12 frames from pass to pass. About 10 to 20 % more work.
- `over`: blocks overlap by half, averaged with a triangular weight. About 1.8 times the work; averaging may soften.
- `fixed`: the stock borders through the new code, one clip, only to check that the new code gives the same picture.
In all three the last short block becomes a full block of 16 frames. The small random draws inside the picture encoder come in another order than before.
Everything else as `far` (doc 47): seed 1247, guidance 1.5, 20 passes, same example frames, mask-only paste.

## Practice check: 4 practice clips (en_kendra_1, en_william_3, enph05hb, en_omar_2), against the existing `far` runs
An arm goes on if, on average over the 4 clips:
1. the gap between border and elsewhere (first two columns above) shrinks by at least half;
2. opening is at most 0.01 lower, detail at least 95 %, flicker at most 1.05 times, LSE-C at most 0.3 lower;
3. the stills and a strip around each border show no new glaring fault.
If both pass, `shift` is taken unless `over` shrinks the gap by at least 20 percentage points more. If none passes, nothing is run on the held-out clips.
Sixteen borders only: this is a go/no-go, not a result. Then: audit of the design, rules for the held-out test, then the run.

## Practice check (2026-12-24, 12:56): `shift` goes on
| 4 clips, mean | `ls` | `far` | `shift` | `over` (3 of 4 clips when written) |
|---|---|---|---|---|
| gap between border and elsewhere | | +0.52 | -0.11 | -0.08 |
| three biggest jumps of a clip | | 1.24 | 1.04 | 1.14 |
| opening | 0.136 | 0.175 | 0.169 | |
| detail against `ls` | 1 | 1.00 | 0.99 | |
| flicker against `ls` | 1 | 0.96 | 0.89 | |
| LSE-C | 7.23 | 7.56 | 7.71 | |

- The new code with fixed borders gives the old picture: mean difference 0.01 of 255 on the first 64 frames (0.53 on the last 13, where the short block became a full one).
- By eye, frames around the worst border of each clip: in en_william_3 `far` loses the lower teeth from one frame to the next exactly at frame 48; `shift` does not. The other three: small changes in both. No new fault.
- `over` costs about 1.8 times the work and does not shrink the gap 20 points more than `shift`, so `shift` is taken.

## Held-out test: rules (written 2026-12-24, about 13:00, before generating)
Clips: the 28 windows of P40 that have speech (6 people; without n38_en_kendra_0 and _3). Arms: `far` (exists, made in the night of the 24th) and `shift` (new). One change: the layout of the blocks (with it, the last short block becomes full and the encoder's small random draws change order).
Not fully held out: the border problem was found on these same `far` runs, so their gap is certain to be large; the question is only whether `shift` removes it. No setting was tuned on them.
1. Numbers: `shift` passes if the border gap shrinks by at least half on average AND the 95 % interval of the change (people, then clips) lies below 0; and the guards hold on average: opening at most 0.01 lower, detail at least 95 %, flicker at most 1.05 times, LSE-C at most 0.3 lower.
2. Reported, deciding nothing: the three biggest jumps of each clip (do sudden jumps fall in total, or only move?), sharpness jumps, everything per person.
3. Eye: 12 blind pairs, 2 per person drawn with seed 4148, sides shuffled, each shown twice. The owner says A, B or same and names sudden flickers.
4. `shift` becomes the base if 1 holds and the owner does not choose `far` more often than `shift`. If 1 holds and the eye says otherwise, the eye wins and `far` stays. A claim that viewers see the difference needs a two-sided sign test p < 0.05 with at least 10 decided pairs.
5. Only clips with both arms count. One seed, one rater.
P40 stops at the owner's 8 decided pairs (5 to 3 for `far` against `ls`): undecided, no claim. `far` is used from here on because of its larger mouth opening and the owner's P39 answers, not because of a proven win.

Later the same day, `over` on all 4 clips: gap -0.13, three biggest jumps 1.09. The choice of `shift` stands. Real cost per 3 s clip with cooling pauses: fixed borders 281 s (one clip), `shift` 379 to 396 s, `over` 552 to 664 s. So `shift` costs about 35 to 40 % more, not the 10 to 20 % written above.

## Amendment 1, after the design audit and before generating the held-out clips (2026-12-24, about 13:10)
An independent audit said FIX FIRST. Changes:
- **Rule 1 could be passed without any benefit:** the gap looks only at frames 16, 32, 48, 64, so jumps that merely move would count as solved (moving the old jumps by 12 frames takes the gap from +0.96 to -0.03). Added to rule 1: the mean of the three biggest jumps of each clip must fall (`shift` minus `far` below 0, with its 95 % interval). The gap is reported at all 16 offsets, and without the border at frame 64, where the full last block is a second change.
- **The practice evidence for sudden jumps is mostly one clip:** three biggest jumps, `far` to `shift`: en_william_3 2.05 to 1.27; the others 0.83 to 0.82, 1.20 to 1.16, 0.90 to 0.92.
- The guards of rule 1 are against `far`, not `ls`.
- **`far` itself has larger sudden jumps than `ls`** in P40 (1.39 against 1.14, interval of the difference 0.12 to 0.40). So part of what `shift` does may be undoing a side effect of the open-mouth example. `ls` is reported next to both.
- Not every flicker is at a border: in n38_tw_raphael_3, named by the owner for blur at the start, the biggest jumps are at frames 13, 14 and 59.
- Eye test: the owner has already judged 8 of these `far` clips. Only the 20 pairs not yet seen are used (pairs 11 to 30 of P40), all of them; raphael has only one.
- The code that handles pictures 16 at a time was added after the practice runs. Before the held-out run, `shift` en_william_3 is made again with it; the mean difference to the first run must be below 0.05 of 255, else it is looked into first.

## Held-out result by numbers (2026-12-24, 21:30): RULE 1 PASS
28 clips, 6 people. Intervals: people first, then clips. Scores: `results/round3/p41_scores.csv`.

| | `ls` | `far` | `shift` | `shift` minus `far` |
|---|---|---|---|---|
| border gap | 0.84 | 0.96 | **0.13** | -0.83 [-1.11, -0.57] |
| three biggest jumps | 1.14 | 1.39 | **1.15** | -0.24 [-0.41, -0.07] |
| flicker (ratio to `far`) | | 1 | 0.94 | |
| lip opening | 0.159 | 0.215 | 0.211 | -0.004 [-0.008, +0.001] |
| detail | 0.843 | 0.869 | 0.859 | -0.010 [-0.023, +0.003] |
| LSE-C | 5.71 | 6.25 | 6.50 | +0.25 [+0.11, +0.38] |

- Every condition of rule 1 holds. Without frame 64 the border gap goes from 0.91 to 0.12 (-0.79 [-1.00, -0.58]).
- **The border gap falls in 28 of 28 clips. The biggest jumps fall on average for all 6 people, but in only 18 of 28 clips** (median -0.10); kendra (-0.03) and omar (-0.08) barely change, and three clips (ig_valentine_2, ig_valentine_3, en_william_2) give half the fall. tw_raphael_3, whose blur the owner named, does not improve (+0.04).
- Mostly removed, not moved: no other position has a large peak, but position 4, also a border in `shift`, rises for all 6 people (-0.08 to +0.09).
- **Honest size:** the biggest jumps fall by about 17 % on average and end near the plain model `ls` (+0.02 [-0.12, +0.15]; four people above, two below). `shift` removes border jumps that both `ls` and `far` have. Whether it also helps `ls` was not tested. We found no sign that it makes big jumps rarer than in `ls`.
- Clips made between 15:35 and 20:03 were made while the laptop was in standby. That changes the time, not the picture (same seed and code); their timings are not used.
- Open: the owner's eye (20 unseen pairs, sent 2026-12-24, about 21:40) only. Until then no claim that people see the difference.
- Result audit (independent, 2026-12-24): SOUND WITH CHANGES; the changes are in the text above. Not checked by it: lip, detail and sync scores from the videos, and that standby left the pictures unchanged. Three of the six people were also in the practice clips.

## Note after P43 (2026-12-24, 23:10)
RULE 1 PASS stays as computed, but one of its parts, the fall of the three biggest jumps, is no longer read as "fewer visible twitches": P43 (doc 51) showed that this score cannot separate faults from fast speech. What stands from the numbers is the border result. Whether viewers see a difference is up to the 20 blind pairs, still open.
