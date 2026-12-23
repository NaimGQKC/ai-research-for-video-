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

## Amendment 1, after the design audit and before generating
- WRONG above: es_gema, es_jordi and es_marta were not new (lip colour and detail were tuned on some of them, and a viewer rated all three before). They also have a headset microphone at the mouth, which the owner
  ruled out of scope and which our bend distorts. All 5 clips are dropped. So this test has 31 clips, 5 faces, and says nothing about new people.
- Eye test: 16 pairs, one per clean footage window (en_william, en_kendra, en_omar, presenter, 4 each). Clips the owner has not seen are preferred. List fixed now (seed 43), sides stay secret:
  1 en_omar_0, 2 en_kendra_3*, 3 enph07hb, 4 enre10hb, 5 en_william_0, 6 en_william_4*, 7 en_omar_4, 8 enph03hb, 9 en_william_2*, 10 en_omar_2*, 11 en_william_3*, 12 enph10hb, 13 en_kendra_4, 14 en_kendra_0*, 15 en_omar_1*, 16 en_kendra_2*  (* = its `ls` version was shown in P32)
- `mix` wins at two-sided p < 0.05 with at least 10 decided pairs. "New glaring fault" = a fault the owner names on the `mix` side only; at most 2.
- Tie rule changed: without a significant winner, `mix` is taken only if it won at least half of the decided pairs and keeps the fault limit, and it is reported as "no difference shown". Speed is not an argument.
- Rules 3 and 4 are close to given, because `mix` starts from a draft that opens wider and copies less. They are checks, not evidence of quality.
