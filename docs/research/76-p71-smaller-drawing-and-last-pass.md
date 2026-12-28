# P71: two cheap ideas from doc 75, practice clips

Written on 28 December 2026 before any clip was made. Source of the ideas: `75-new-ways-to-cut-compute.md` (ideas 3 and 5).

**Base:** 4 passes (999, 645, 343, 24), runs `p70_b4_*`, four practice clips, same seed, sound, reference frames, 8-bit file, InsightFace as in the base.
**Arms, one change each:**
- `last`: the run without sound is left out in the last pass only (step 24). 7 network runs per block instead of 8. Not the same as `early` and `g1` of P49, which dropped it in half or all of the passes and failed.
- `r448`: the network draws at 448 instead of 512 pixels. About 75 % of the network and coder work (calculated). Not the same as the crop of P51, which cut the forehead away; here the whole face stays, only smaller.

**The fair opponent:** 3 passes at 512 (`p70_b3_*`), 6 runs per block. `r448` costs the same as that. A trick that is not better than simply one pass fewer is not worth having.

**Goes on to 28 clips if**, against the base on the mean of the clips: opening at most 0.01 lower, closed share at most 0.03 lower, LSE-C at most 0.3 lower, finest and medium detail at most 0.05 lower, boil within 0.10, no new fault in the stills. In addition `r448` must be better than 3 passes in at least three of these six numbers and not clearly worse (more than half a limit) in any.
**Weak:** four clips can only throw something out, not prove it. The detail measure compares with the real footage at the same size, so a softer drawing shows.
**Combination** only after both have passed alone, as its own test.

# Result (28 December, 01:15), four practice clips
| | 4 passes | 3 passes | `last` | `r448` | limit against 4 passes |
|---|---|---|---|---|---|
| network runs per block | 8 | 6 | 7 | 8, each about 25 % smaller | |
| opening | 0.176 | 0.169 | 0.173 | 0.226 | 0.166 |
| closed share | 0.160 | 0.170 | 0.160 | **0.106** | 0.130 |
| LSE-C | 7.69 | 7.64 | 7.40 | 7.42 | 7.39 |
| finest detail | 0.767 | 0.760 | 0.766 | 1.092 | 0.717 |
| medium detail | 0.895 | 0.884 | 0.892 | 1.049 | 0.845 |
| boil | 0.705 | 0.755 | 0.701 | **0.508** | 0.605 to 0.805 |

**`r448` fails, closed.** The stills show grey blocks along the whole edge of the redrawn area and thin vertical lines beside the nose, in all three people looked at; the high "detail" is these faults, not sharpness. The mouth opens too far and closes too rarely. Likely the network has learned its fixed mask at its fixed size. I first suspected that the edge misses the network's 8-pixel grid at 448; it misses it at 512 too (158 half cells against 135), so that is not the explanation.

**`last` stays inside every limit, but only just** (LSE-C -0.29, limit -0.30; one clip -0.70), and saves one run of eight. 3 passes save two runs of eight and lose less sync (-0.05). By the sentence written above ("a trick that is not better than simply one pass fewer is not worth having") `last` is set aside, although it met the numbers for going on.

# P73, written before the clips: 3 passes on the 28 clips
Same as Amendment 1 of doc 73, with the plan 999, 500, 24. Base: 7 passes (`p54_c7q8_*`), so that small losses cannot add up unseen. Limits of P54 on the mean of the people, all six numbers. In addition, against 4 passes: LSE-C at most 0.15 lower and closed share at most 0.03 lower. Stills of the two worst clips are looked at.
**If it passes:** one finished video of the owner with 3 passes, only after they have answered on 4. Until then nothing changes in the product.

**P73, result (28 clips, 6 people): PASSED.** Against 7 passes: LSE-C -0.11 (-0.17 to -0.05, limit -0.30), closed share +0.003, detail -0.010 and -0.013, restless skin +0.071 (+0.063 to +0.082, limit 0.10: the nearest to its limit). Against 4 passes: LSE-C -0.04 (limit -0.15), closed share +0.006. Weakest single clips: ig_valentine_3 (LSE-C -0.38 against 7), en_kendra_4 (-0.51 against 4). Next: the video `v14` once more with 3 passes, everything else the same (`LS_PASSES=3`), for the owner's eye.
Stills of the two weakest clips (8 moments each, 7 / 4 / 3 passes under each other): same mouth shapes and teeth, no fault seen; in one moment of en_kendra_4 the mouth is open a little less with 3.

**The same finished video with 3 and 4 passes (`v14p3`, `v14`; same voice, footage and cuts, neither uses the store):** lip drawing 424 s against 546 s (22 % less; the network alone 264 against 382 s), graphics memory the same (2.9 GB). LSE-C 8.83 against 8.86, offset 0 for both. In the nine most different moments mouth shapes and teeth look the same. Sent to the owner; 4 stays the default until they answer.
