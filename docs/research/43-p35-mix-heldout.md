# 43 - P35: the mix (our draft + last 35 % of LatentSync), held-out (2026-12-23)

Arms: `mix` = MuseTalk 1.5 + package + overlap fix (doc 41 `auto`) as draft, then LatentSync 1.6 for the last 7 of 20 passes, guidance 1.5, closed-mouth reference, seed 1247, mask-only paste on the original frames.
`ls` = LatentSync alone (doc 40, current best base). `auto` = the draft itself. All settings frozen.
Clips: the 31 of P32 (faces used for tuning) plus 5 clips of 3 people never used for tuning any of this (es_gema 1, 4; es_jordi 1; es_marta 0, 2) = 36 clips.

## Rules (written before generating)
1. Eye (decides): blind pairs `mix` against `ls`, sides shuffled, both on the same original frames, no footage window twice. 14 pairs: the 5 new clips plus 9 from en_william, en_kendra, en_omar and the presenter
   (en_sudha left out: owner calls that footage too bad). `mix` becomes the base if it wins the two-sided sign test at p < 0.05 with at least 10 decided pairs and has a new glaring fault in at most 2 of 14.
2. Sync, supporting only: LSE-C `mix` minus `ls`, 95 % interval (faces, then clips) above -0.30. The score favours LatentSync-type pictures, so it cannot decide.
3. Copying: similarity to the old mouth, `mix` not above `ls` on average.
4. Movement: mouth opening (90th percentile) of `mix` above `ls` on average, interval above 0.
5. Reported: flicker, `mix` against `auto` on all numbers, new people separately.
If rule 1 is a tie but 2 to 4 hold, `mix` is still taken: it is about twice as fast. One seed: every statement is about one run per clip.
