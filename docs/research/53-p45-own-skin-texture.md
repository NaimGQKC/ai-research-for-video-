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
