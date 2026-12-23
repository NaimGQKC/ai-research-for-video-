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

## Measured result (written before the owner's answers; 31 held-out clips, none of the 3 practice clips among them)
| | real footage | draft (`auto`) | LatentSync (`ls`) | `mix` | `mix` minus `ls` (95 %) |
|---|---|---|---|---|---|
| LSE-C | - | 5.00 | 6.77 | 6.81 | +0.05 (-0.77..0.48) |
| like the old mouth | 1.00 | 0.19 | 0.39 | 0.20 | -0.19 (-0.30..-0.11) |
| mouth opening, 90th percentile | 0.198 | 0.191 | 0.159 | 0.186 | +0.027 (-0.013..0.066) |
| share of frames closed | 0.19 | 0.20 | 0.24 | 0.19 | -0.05 (-0.15..0.17) |
| lip flicker | 0.65 | 0.73 | 0.85 | 0.84 | -0.00 (-0.13..0.29) |

- Rule 2 (sync, lower end above -0.30): **NOT met.** The gain on the practice clips (8.06 against 7.55) did not hold. `mix` is higher on 17 of 31 clips.
- Rule 3 (copying not above `ls`): met, about half as much.
- Rule 4 (wider opening, interval above 0): **NOT met.** Average is wider and close to real, but the interval includes 0.
- One face goes the other way on everything: en_omar (4 clips, beard) has LSE-C -1.44, mouth opening -0.06, flicker +0.56. All 4 of his clips score lower. The other four faces: LSE-C -0.37 to +0.79. Cause not known.
- Against our draft: LSE-C +1.81 (0.79..2.46) with the same mouth opening (-0.004), so the repaint raises the score without shrinking the movement. The score favours LatentSync-type pictures.
- Rule 1 (eye) decides and is open: 16 pairs sent to the owner.

## Owner's answers (16 blind pairs, saved before the key was opened: `results/round3/p35_eye_answers.csv`)
- `mix` 6, `ls` 7, no difference 3; two-sided p = 1.0. **Rule 1 NOT met.** Tie rule: `mix` needed at least half of the decided pairs (6 of 13) and at most 2 faults of its own. It fails both (faults named on the `mix` side in pairs 1, 5, 7, 8, 9, 10, 12, 15; some of these also on the other side). **LatentSync alone stays the base.**
- By face: en_omar 0 of 4 for `mix`; en_kendra 2 of 2 (2 ties); en_william 2 of 3 (1 tie); presenter 2 of 4. Pair 13 is ambiguous (better quality against fits the person better); counted by quality.
- `mix` is faulted for smudging ("diffusion"), part of a moustache erased, the upper lip merging upwards. `ls` is faulted for lips that do not open. So each still has the weakness of its source.
- The owner calls most pairs very good, and calls the two men with fuller lips the weak spot of both versions. Two faces are not enough to say whether lip size, skin tone, beard, lighting or video quality is the cause.

## Why the smudging (measured after the answers, same 16 clips, `harness/eval/p35_texture.py`)
Fine detail around the lips as a share of the real frame's: above the lips draft 0.78, `mix` 0.69, `ls` 0.85; below 0.96, 0.70, 0.78. `mix` is below `ls` on 16 of 16 clips above the lips and 13 of 16 below. Lowest above: en_william, 0.50 against 0.76.
The overlap fix also chose its deepest upper-lip cut (11) on all 8 en_omar and en_william clips.
Reading (not proven): the last 7 passes do not put back detail that the draft had already lost. Next test (P36): all 20 passes, draft only around the lips.
