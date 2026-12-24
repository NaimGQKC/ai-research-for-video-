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

## Scores (2026-12-24, 09:20). They decide nothing; the owner's eye test is still open
All 30 pairs were made (03:19 to 08:50), no window skipped. Per clip: `results/round3/p40_scores.csv`. Mean over 30 clips, `far` minus `ls` with a 95 % interval (people, then clips):
| | real | `ls` | `far` | difference |
|---|---|---|---|---|
| opening (90th percentile) | 0.236 | 0.152 | 0.206 | +0.054 [+0.038, +0.069], up in 29 of 30 |
| share of closed frames | 0.094 | 0.226 | 0.118 | -0.108 [-0.181, -0.042] |
| lip movement equal to the original's | | 0.312 | 0.278 | -0.034 [-0.109, +0.029] |
| flicker | 0.921 | 0.983 | 1.010 | +0.027 [-0.107, +0.140] |
| LSE-C (sync score) | | 5.39 | 5.87 | +0.485 [+0.262, +0.713], up in 25 of 30 |
| detail above the lips, `far` / `ls` | | | | 1.04 (lowest person: en_omar 0.95) |

- Opening rises for all six people: kendra +0.029, valentine +0.036, presenter +0.052, raphael +0.065, omar +0.071, william +0.073. The two new people: +0.036 and +0.065. Without the three short-distance windows: +0.054, LSE-C +0.446.
- Flicker rises for four people (raphael +0.17, william +0.12, kendra +0.10, valentine +0.09) and falls for the presenter (-0.24) and omar (-0.08).
- Copying (rule 3, `harness/eval/p40_example_copy.py`): similarity to the same moment 0.663 (`ls` 0.684); to its own example 0.567 (`ls` 0.769); frames above 0.95 with their own example 2.5 % (`ls` 20 %). The `ls` figure is raised by closed lips looking alike and by frames that are their own example.
- The most similar `far` frame of each of the 12 highest clips, by eye: several (presenter_0, omar_3, kendra_4, omar_4) show nearly the example's teeth and lip shape. So `far` can borrow an example's mouth for a moment; it is rare by this measure, not absent.
- The sync offset of four videos (two per arm) is far outside the usual 0 or +1, so SyncNet did not find a clear match there; those values are not usable as offsets.
- The interval rests on six people and one seed. Contact sheets of all pairs were checked for broken output, not judged for quality.

## Owner's answers, part 1 of 3 (pairs 1 to 10, 2026-12-24, about 11:40; seen on a phone, in the street)
- **My mistake, pairs 1 and 2:** n38_en_kendra_0 and n38_en_kendra_3 have music and no speech. The window picker looked at loudness, not at speech. Checked afterwards with a speech recogniser (whisper-small) on all 30: only these two have no words. Both are left out of the eye test and of the scores, for both arms; 28 pairs remain. The odd sync offsets noted above came from these two clips.
- Eight decided so far: `far` 5 (valentine_0, raphael_2, william_4, presenter_4, raphael_4), `ls` 3 (raphael_1, raphael_3, presenter_3). Too few for rule 1; no conclusion.
- Faults named: `far` raphael_3 "small weird diffusion right at the beginning"; `ls` raphael_4 "weird diffusions at random times". In general: the reason to reject a clip was a sudden flicker or blur and a twitch of the mouth. Followed up in doc 48.

Scores again without the two clips (28 clips; these replace the table above):
- open_p90: `ls` 0.159, `far` 0.215, difference +0.056 [+0.038, +0.069], up in 27 of 28
- closed: `ls` 0.181, `far` 0.090, difference -0.091 [-0.153, -0.038], up in 2 of 28
- corr_source: `ls` 0.312, `far` 0.274, difference -0.038 [-0.116, +0.028], up in 12 of 28
- flicker: `ls` 1.024, `far` 1.042, difference +0.018 [-0.111, +0.132], up in 17 of 28
- lse_c: `ls` 5.711, `far` 6.249, difference +0.538 [+0.319, +0.828], up in 25 of 28
