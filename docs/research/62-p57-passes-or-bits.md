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

## P58 result (2026-12-25, evening): 10 passes become the default
Order shown: 1 = 10 passes, 2 = 7 passes, 3 = 20 passes. Owner: "extremely similar. Maybe I would say that 1 and 3 were better than 2 ... 2 did like a slightly weird thing on the lips at one point ... nothing major". Lip sync "really great".
By the rule set beforehand (7 passes put last) **the cheapest version not criticised, 10 passes with the 8-bit file, becomes the default.** The size saving stays whole; the cost is time, 1171 s against 866 s for this 17 s part (about 35 % more, not a clean timing). A weak, unsure answer: one clip, one viewer. It points the same way as the earlier own clip and the 12 pairs. The 10-pass version was not run through the 28-clip check with the 8-bit file; P46 tested 10 passes with the 16-bit file only.

**Cheeks.** The owner: "my cheeks are getting slightly diffused". Checked on the same section (`p59_cheeks.py`, `p59_colour.py`, `results/p57/cheeks_me45b.txt`): the finest detail on the cheeks is 0.74 to 0.79 of the footage in all three versions (untouched forehead 1.00), medium detail 0.86 to 1.02, and the cheeks are 1 to 2 Lab units redder and 1 to 2 darker. In stills the cheeks are smoother and the blush blotchier than in the footage. **So the owner is right, and it comes from the method, not from fewer passes.** Chin numbers are not used: the chin moves with the new words.
Two earlier repairs did not convince on the owner's own clip: `calm` (doc 50, keeps the real cheeks, lost) and `skin` (doc 53, own fine texture, "don't see the difference"). A next try must differ from both; colour (redness) has not been repaired yet on this clip.

# P59. Cheeks: one steady colour correction, and own skin on top (written 2026-12-25, 17:50, before any picture)
**Idea.** `calm` put the real cheeks back frame by frame and brought the shadow movement of the old words with them. New: take the slow colour difference made minus footage on the cheeks, **average it over the whole clip into one fixed map**, and subtract that map from every frame. A fixed map cannot add any movement. It only repairs what is always wrong (too red, too dark), not the lost pores. For the pores: the own-texture step of doc 53, unchanged.
**Clip:** the owner's me45b with 10 passes, same 200 frames as P58. Versions: `now`, `steady`, `steady + skin`.
**Goes to the owner only if** the redness error on both cheeks at least halves and total shading movement on the cheeks does not rise by more than 2 %. (Redness falls partly by construction, so this only checks that it works.) Then blind, full size, one after the other. The owner's eye decides; one clip, no claim. Stills are looked at first.

**P59 checks (2026-12-25, 17:47), before the owner saw it** (`results/p57/p59_steady_skin.txt`, frames 192 to 392):
| | now | steady | steady + skin | footage |
|---|---|---|---|---|
| redness error, left / right cheek (Lab) | 1.74 / 1.01 | 0.53 / 0.41 | 0.55 / 0.43 | 0 |
| darkness error, left / right cheek | -1.00 / -2.34 | -0.12 / -0.46 | -0.30 / -0.64 | 0 |
| finest detail, left / right cheek | 0.74 / 0.75 | 0.75 / 0.78 | 0.82 / 0.82 | 1 |
| shading movement on the cheeks | 2.674 | 2.674 | 2.675 | 2.834 |

Both conditions met. Stills: pores and lip lines partly back, blush closer to the footage, no fault seen. About a fifth of the finest cheek detail is still missing. Sent blind, order shuffled, key closed.

## P59 result (2026-12-25, 20:20): no visible difference, not taken
Order shown: 1 = now, 2 = steady, 3 = steady + skin. Owner: "1 and 2 and 3 felt similar." So the correction halves the measured redness error and brings back 7 to 8 points of fine cheek detail, and one viewer does not see it. **Both steps are left out of the default:** they cost time and code for nothing visible. This is the third cheek repair the owner does not prefer or notice (`calm`, `skin`, `steady`). Cheek work stops here until a viewer points at a cheek fault in a clip made with the default. One clip, one viewer, full size: this does not show that nobody can see it.
