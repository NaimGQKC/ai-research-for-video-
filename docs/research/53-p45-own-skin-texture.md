# P45. Put the person's own fine skin and lip texture back

Written 2026-12-25, 00:25, after looking at stills of 4 practice clips, before the owner's clip or any held-out clip was made.

**Why.** The mouth looks "diffused". The model paints smooth skin; more passes do not help and the noise trick failed (doc 52). But the real footage of the same moment holds the pores, hairs and lip lines.

**How** (`harness/product/seam/mesh.py`, `skin.py`; processor only, seconds per clip). Known tricks joined: frequency separation from photo retouching and mesh warping. No claim of newness; not searched yet.
1. Find 468 face points in the made and in the real picture of the same frame.
2. Take only the very fine detail of the real frame (finer than a blur of 2 px at 512).
3. Bend it so that each bit of skin lands where the same skin is in the made face, and let it replace the made fine detail. Relative to local brightness.
4. Not in the mouth opening, not on the line where the lips meet, not at the corners, and fading out where skin would be stretched or squeezed about 1.5 times or more.
Shading, colours, lip shape, teeth and all movement stay the model's. This is the difference from `calm` (doc 50), which kept the real cheeks and with them the movement of the old words.

**Practice, 4 clips:** beard hairs, lip lines and lip shine come back clearly on en_omar_2; little to see on enph05hb, en_william_3 and en_kendra_1 (soft footage or smooth skin). Two faults seen and fixed: the old lip line at a mouth corner, and a streak where a wide-open real mouth was squeezed into a closed one. Texture crawl after following the movement, times amount of texture, real footage = 1: `shift` 0.48 and 0.55, `skin` 0.90 and 1.19 (enph05hb, en_omar_2). So on one of two clips it crawls a little more than in real footage.

**Rules.**
1. Owner's clip, blind, A/B: old against `skin`. One clip: only a pointer.
2. Known people: the 28 P41 clips, `shift` against `skin` on the same runs. 20 blind pairs, people balanced (seed 4500), sides shuffled. The owner says which looks more real, and names crawling, dirt or doubled lines.
3. `skin` becomes the base if chosen more often than `shift`; a claim needs a two-sided sign test p < 0.05 with at least 10 decided pairs. Weak evidence either way: 28 clips, 6 known people, one rater.
4. Guards that may stop it: LSE-C at most 0.3 lower, opening at most 0.01 lower.
5. Before the owner sees pairs I look at stills of all 28; clips with a glaring fault stay in the test and are reported.

## Amendment 1 (2026-12-25, 00:30), before any of the 28 clips and before the owner saw anything
On the owner's clip (hard sunlight) the first version drew thin bright outlines along the jaw, the nose shadow and the shadow under the lip. Added: texture only inside the face and away from strong edges in either picture (`E0` 0.03), and its strength is capped. A wider band of detail (blur 4 px) gave slightly more shine and stubble but odd marks under the presenter's lip. **Frozen: blur 2 px, amount 1, `E0` 0.03, `ST` 1.** With the edge rule the gain on the practice clips is smaller than before. A mole can show slightly doubled when it sits in both pictures at slightly different places.

## Amendment 2 (2026-12-25, 00:35), after my look at the stills of all 28, before any blind answer
On 18 of the 28 clips (kendra, william, valentine, raphael) the texture changes the picture by at most 3 to 4 grey levels of 255: their footage is soft itself, there is nothing to bring back. On the 10 clips of omar and the presenter it is 10 to 15, and pores, beard hairs and lip lines are back; no glaring fault seen in the worst frame of each clip. Blind pairs that look identical would only tire the rater. **The eye test therefore uses exactly those 10 clips** (chosen by the size of the change, not by which side looks better), plus the owner's own clip. 9 of 10 are needed for p < 0.05. Any result holds only for people filmed sharply: 2 people and the owner.

## Amendment 3 (2026-12-25, 00:38), before any blind answer
In the owner's pair, looked at by me before sending, a mole on the chin faded: its real copy landed a few pixels beside the made one. Added a fine alignment step after the mesh (small smooth optical flow, at most 7 px of 512, steadied over frames; `FINE` 1). The mole is one dot again, a little paler; beard texture sits on the beard edge. This version (`p45_fin_`) is the one shown. Setting frozen again; nothing had been shown to the owner. The 10 test clips and rules stay.

## Numbers on the 10 test clips (2026-12-25, 00:55), before any blind answer
| | shift | skin | real |
|---|---|---|---|
| finest detail | 0.59 | 0.66 | 1 |
| finest detail, skin only | 0.58 | 0.67 | 1 |
| change of detail from frame to frame, per amount of detail | 1.20 | 1.52 | 1 |
| lip opening / LSE-C | 0.196 / 7.19 | 0.195 / 7.25 | |

Guards of rule 4 passed. **Warning: the texture is less steady than real skin.** Per amount of detail it changes about 1.5 times as much from frame to frame as in the footage (`shift` 1.2 times); multiplied by the amount (0.67 and 0.58) that is 1.02 and 0.70 of real. It could show as shimmer in motion. The average gain in detail is small (0.59 to 0.66); about five sixths of the gap to real footage stays (0.41 to 0.34). Stills looked better than these numbers suggest; the owner's eye decides. Sent to the owner at about 00:58: own clip and the 10 pairs.

**Time, measured** (owner's clip, 14.5 s, 363 frames, processor, another scoring job running beside it): face mesh 16 s, texture 109 s, together about 2 minutes. The "seconds per clip" above was a guess and is wrong for clips of this length; making the mouth itself takes about 28 minutes.

## Result (2026-12-25, about 01:55). Answers saved in `results/round3/p45_answers.txt` before the keys were opened
- **10 pairs: skin 6, old 2, same 2.** Two-sided sign test on the 8 decided pairs p = 0.29; fewer than 10 decided. **No claim.** Presenter 3 of 3 decided, omar 3 of 5.
- **Owner's own clip: old, "i dont really see the difference ngl".** So on the owner's footage the step is not worth much.
- By rule 3 (chosen more often) `skin` becomes the base for sharply filmed people, as a mild preference and not a proven gain. For the owner's clip it is optional.
- One rater, 2 people, two answers unsure (2 was "maybe"). The owner did not know the language in several clips.
- **More important remark:** pair 6 (presenter_1, both versions): diffusion when the face moves, weak lip sync. That fault is in the made mouth itself; texture does not touch it. Next target.
