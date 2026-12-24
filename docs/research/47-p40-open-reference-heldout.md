# 47 - P40: open-mouth example, on held-out footage (rules written 2026-12-24 about 02:45, before generating)
## What the practice clips showed (P39, 5 clips, exploration; means)
| | opening | detail above lips vs `ls` | flicker vs `ls` | copying vs `ls` |
|---|---|---|---|---|
| real | 0.211 | | | |
| `ls` | 0.134 | 1 | 1 | 0 |
| `early` | 0.166 | 1.02 | 1.16 (limit 1.15, missed) | -0.039 |
| `open` | 0.185 | 1.05 | 1.00 | +0.023 |
`open` met all numeric aims. Seen in the stills: en_kendra_1, one frame shows the same teeth as the original frame, because the nearest open frame was that frame itself. That is copying, and the average score hides it.
So a change before the held-out test: `far` = the example is the nearest open frame (widest 20 %) at least 15 frames (0.6 s) away.

## Test
Arms: `far` and `ls`. Same seed (1247), guidance 1.5, 20 passes, mask-only paste; the only difference is `ref_map`.
Clips: 30 windows, 5 each of 6 people (en_omar, en_william, en_kendra, presenter, tw_raphael, ig_valentine), each with the person's own voice from another moment. The last two people were never used before. Interleaved, one window per person per round.
Go/no-go before the run, on the practice clips ready by then (at least 3): `far` opens at least 0.02 more than `ls`, detail at least 95 %, flicker at most 1.15 times, no new glaring fault in the stills. If it fails, `open` is not run instead without new rules; the night then only makes the `ls` arm.

## Rules
1. Eye (decides): blind pairs, sides shuffled. `far` becomes the base if it wins a two-sided sign test at p < 0.05 with at least 10 decided pairs, faults named only on the `far` side are not more than faults named only on the `ls` side, and no person prefers `ls` in 4 or more of 5 pairs. Otherwise `ls` stays.
2. Reported, deciding nothing: opening, copying, flicker, share of closed frames, detail, LSE-C, all per person, 95 % interval (people, then clips).
3. Copying check: similarity between made mouth and original mouth per frame, `far` against `ls`; and the frames with the highest similarity looked at by eye.
4. If time runs out, only complete pairs count and the number of clips is stated.
One rater, one seed. The opening aim was chosen because the owner named closed lips as the fault.
