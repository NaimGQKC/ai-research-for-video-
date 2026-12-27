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
