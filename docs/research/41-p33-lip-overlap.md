# 41 - P33: the lip overlap, where it comes from and a fix (2026-12-23)

## Cause (looked at on en_william_4, en_kendra_0, en_omar_1)
The model alone draws a clean mouth with no second lip. Our tight paste cuts along the person's REAL lip line, so where the real lips reach further than the drawn ones, a rim of them stays visible
around the new mouth. It shows most when the real lips are fuller, or the original mouth was wider open, than the drawn mouth. The tracked upper-lip line can also sit below the true edge (en_william).

## Fix `auto` (`harness/product/seam/fit_lips.py`)
Bend the real frame so that the real lip outline lands just inside the drawn one (3 px of a 256-px face), together with the jaw bend we already had, then paste only the drawn mouth. Skin and beard stay real pixels.
For the upper lip the depth is 3, 7 or 11 px, one value per clip: the one leaving the weakest line on every 8th frame. The other idea, `wide` (paste a wider area), hid the rim but smeared the beard; dropped.
Tuned by eye on the 5 tuning clips. Line strength there (package -> depth 3 / 7 / 11): en_william_1 3.93 -> 3.72 / 3.32 / 3.08, en_kendra_1 2.44 -> 1.91 / 1.94 / 2.11, enph05hb 1.90 -> 1.87 / 2.01 / 2.23,
en_sudha_2 1.51 -> 1.35 / 1.31 / 1.36, en_omar_3 4.87 -> 5.44 / 5.25 / 4.80 (beard: the measure also sees the moustache edge, so it is weak on bearded faces).
Too deep (15) smears the chin of the presenter.

## Rules for the held-out test (written before running it)
Clips: the 31 of P32. Three of them (named above) were looked at to find the cause, so they are reported but the numbers are also given without them.
1. Line strength: `auto` below `pk` on average, 95 % interval (faces, then clips) below 0.
2. Sync: LSE-C `auto` minus `pk`, lower bound above -0.20.
3. Flicker of lip lightness: median ratio to `pk` at most 1.10.
4. Eye (decides): blind pairs `auto` against LatentSync, side shuffled, en_sudha left out (owner: footage too bad), no window twice, includes faces not used for tuning. `auto` replaces LatentSync as base if it wins
   the two-sided sign test at p < 0.05. If neither wins, `auto` is preferred for being about 60 times faster and copying the old mouth less. If LatentSync wins, it is the base.
