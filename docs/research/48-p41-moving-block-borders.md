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
