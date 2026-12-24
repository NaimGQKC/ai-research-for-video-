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

## Amendment 1, after the design audit and before generating (2026-12-24, about 02:50)
- Script: a bad window is skipped and logged instead of ending the night; no new pair starts after 09:20; only complete pairs are used; the blind video is made first, then the scores. A crash of the practice check is reported as such, not as a failed check.
- 15 frames does not fully separate examples from their own moment: LatentSync works in 16-frame chunks with links between frames. On the 20 ready windows 0 to 4 % of frames have their own original somewhere in the chunk's examples, 5 to 26 % one within 3 frames. In n38_en_william_4 the distance falls to 13. Left as it is (a change would void the practice check); those frames are looked at.
- `far` can also copy its EXAMPLE frame, which the similarity to the same moment cannot see. Added to rule 3: similarity of each made mouth to its own example, both arms.
- `far` against `ls` changes two things: how open the example is, and how far away (`ls` often has itself as example). Any claim is about the recipe, not about openness alone.
- Four of the six people were used for tuning. tw_raphael and ig_valentine are reported separately.
- Rule 1, last part: a person with fewer than 5 pairs counts as against `far` when at least 80 % of their pairs (and at least 3) prefer `ls`.

## Practice check (2026-12-24, 03:04): GO
4 clips: opening 0.175 against 0.136 for `ls` (+0.039), detail 1.00, flicker 0.96, copying -0.005, LSE-C 7.56 against 7.23. Stills: the copied teeth of en_kendra_1 are gone; no new glaring fault. On enph05hb and en_omar_2 the gain is small (+0.008 and +0.013).
Found when the job list was built (before generating): the smallest distance is also below 15 in n38_tw_raphael_2 (14) and n38_tw_raphael_4 (8), because their open frames sit close together. Kept, disclosed; results are also given without the three short-distance windows.
