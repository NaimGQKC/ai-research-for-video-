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
