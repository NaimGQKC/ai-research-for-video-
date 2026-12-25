# P57. Passes or bits: which one makes the owner's clip softer?

Written 2026-12-25 evening, before the clip.

**Why.** On their own clip the owner preferred 20 passes with 16-bit weights over the small version (7 passes, 8-bit) and named "a little bit too much diffusion". The small version changes two things. Only the 8 bits save gigabytes; the 7 passes only save time. The owner puts size first and time second, so if the passes are to blame, more passes with the small file keep the whole size saving.

**Run:** the owner's 14.5 s again, 8-bit file, 20 passes, everything else as before (`me_me45a_q20`).
**Read-out, one clip, no claim:** difference in the picture around the mouth between (20, 16-bit) and (20, 8-bit), against the difference between (20, 16-bit) and (7, 8-bit). If the first is under a third of the second, the passes make most of the change, and the next step is a blind choice for the owner between 7 and more passes with the small file. If not, the 8-bit file has to be looked at first.

## Result (2026-12-25, 16:55): the passes, not the bits
Owner's clip, 363 frames, area below the nose, distance to the 20-pass 16-bit run (`results/p57/parts.txt`):
| | picture difference (of 255) | near the lips | finest / medium detail | detail jumps from frame to frame |
|---|---|---|---|---|
| 20 passes, 16-bit | 0 | 0 | 0.629 / 0.805 | 0.815 |
| 20 passes, 8-bit | 0.50 | 0.39 | 0.624 / 0.800 | 0.806 |
| 7 passes, 8-bit | 2.44 | 1.83 | 0.639 / 0.821 | 0.853 |

0.50 is a fifth of 2.44, under the third set beforehand: **the file size is not what changes the picture.** None of these numbers shows the 7-pass version to be softer; it only swings a little more from frame to frame. So what the owner called diffusion is not explained yet. One clip.

# P58. 7, 10 or 20 passes on the owner's face (written before the clips, 2026-12-25, 16:55)
Second part of the owner's video (me45b, 17 s), not used in the earlier pair. 7 and 10 passes with the 8-bit file are new; 20 passes are the 16-bit run of 2026-12-24, which P57 shows to be nearly the same picture as with the small file. 10 passes are the plain ones of P46.
**Shown:** one 8 s section at full size, one version after the other, order shuffled, compressed once. Section: the 200 frames with the most head movement in the footage, because that is where diffusion was seen; chosen by the numbers, not by looking at results.
**Rule:** 7 passes stay unless the owner puts them last or names diffusion only there. Then the cheapest version not criticised becomes the default. One clip, one viewer: a choice for the product, not a claim.

**P58 made and sent (2026-12-25, evening), answer open.** `harness/product/seam/me_three.py`, frames 192 to 392 of me45b (head movement 4.1 pixels per frame, whole part 3.3). Wall time for the 17 s part: 866 s with 7 passes, 1171 s with 10; the voice job ran on the processor during part of it, so not a clean timing. Memory held 3.3 GB in both.
Stills of seven moments look alike in all three versions. Colour of the repainted area against the footage, this section only (`results/p57/colour_me45b.txt`): green and blue about 4 of 255 lower in all three versions, so this small shift comes from the method, not from fewer passes. No explanation yet for the diffusion the owner saw.
