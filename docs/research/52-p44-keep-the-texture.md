# P44. Keep the skin and lip texture: tell the model there is a little less noise

Written 2026-12-24, about 22:53, before any result (one smoke clip was running).

**Why.** The owner and a friend find the mouth "diffused". Diagnostic (`harness/eval/p44_compressor.py`, 12 clips of 6 people and the owner's): the picture compressor alone keeps 0.94 of the finest detail in the lower face, the finished clips 0.64 (owner 0.59). The loss arises in the 20 repainting passes.

**The trick (known: "lying sigma", "detail daemon" in the image-making community; whether anyone used it for lip sync is unknown to us, no search done yet).** In the 16 middle passes (noise level 100 to 900 of 1000) the model is told the noise is a little lower than it is. It removes a little less each time, and more texture survives. No training, same number of passes, same cost.

## Practice (4 practice clips, 4 people: en_kendra_1, en_william_3, enph05hb, en_omar_2)
| arm | change against `shift` (P41, exists) |
|---|---|
| `lie05` | told 5 % less noise |
| `lie10` | told 10 % less noise |
| `st40` | 40 passes instead of 20 (twice the cost; asks if softness is only too few passes) |
| `sharp` | no graphics card: plain sharpening of the `shift` pictures (radius 0.7 against 1.8 px, amount 0.8) |

**Ruler** (`harness/eval/p44_detail.py`, share of the person's own real footage): fine and medium detail, skin only, "boil" (detail that changes from frame to frame after following the movement), "stuck" (detail that stays on the glass while the skin moves), lip gloss. Known answers, 2 clips: added crawling noise takes boil from 0.68 to 1.40; added fixed noise takes stuck from 0.02 to 0.32; plain sharpening takes fine from 0.72 to 0.93 and leaves both alone.
**So the detail number alone proves nothing: simple sharpening raises it for free.** The trick must add something sharpening cannot.

**Go rule for `lie05` / `lie10` / `st40`,** means over the 4 clips against `shift`:
1. fine detail at least +0.08, and fine and medium not above 1.05;
2. boil at most +0.15, stuck at most +0.08;
3. opening at most 0.01 lower, LSE-C at most 0.3 lower;
4. stills of all 4 clips: no new glaring fault (grain, painted lips, changed teeth or colour).
If more than one passes: the cheapest; between the two lies the one with fine detail nearer to 1. If none passes, nothing is made on the held-out clips and only `sharp` goes to the owner's eye.

## Held-out (only after a go)
Clips: the 28 P41 windows (6 people), winner against the existing `shift` runs, same seed, same example frames. About 3 hours.
- Numbers may only stop it (rule 2 and 3 above, on the means, with 95 % intervals, people then clips), not pass it.
- Eye: blind pairs, sides shuffled, 2 per person drawn with seed 4400. **Set 1: winner against `shift`. Set 2: winner against `sharp`,** the free rival. Owner says which looks more real and names faults.
- The winner becomes the base if it is chosen more often than the other in both sets; a claim needs a two-sided sign test p < 0.05 with at least 10 decided pairs per set. If it beats `shift` but not `sharp`, sharpening is used, because it is free.

**Limits.** One seed, one rater, 3-second clips. All frames share one start noise, so leftover noise could look like dirt on the glass; that is what "stuck" is for.

## Amendment 1, after the design audit and one trial clip (2026-12-24, 23:10). It replaces the rules above where they differ
Audit: maths correct, FIX FIRST on the rules. Known at this point: `lie05` on en_kendra_1 raises fine detail only from 0.79 to 0.81.
1. **Dose first.** `lie05` is dropped as too weak. `lie10`, `lie20`, `lie35` on 2 practice clips whose footage really holds fine detail (enph05hb, en_omar_2). The smallest dose that passes rule 3 there goes on to the other 2 practice clips.
2. **Ruler.** Where the footage is coarser than the model's picture, the detail bands are widened to whole footage pixels, so detail that can never reach the finished clip does not count. Lip gloss is dropped (the lip outline of the made mouth comes from another model).
3. **Go rule against `shift`:** fine at least +0.08, fine and medium at most 1.05; **stuck at most +0.03; boil within 0.10 either way** (mild frozen grain passed the old limits: fine 0.72 to 0.99, stuck +0.05, boil -0.21); opening at most 0.01 lower; LSE-C at most 0.3 lower; no new fault in the stills.
4. **Rival at equal detail:** `sharp` is set to the same fine detail as the winner. If the winner's stills show nothing that `sharp` lacks, the 3-hour run is not started and `sharp` goes to the owner's eye alone.
5. **The 28 clips are not fresh** (used in P40, P41, P43, same 6 people as the diagnostic) and fewer than 30: any result is called a confirmation on known people, weak evidence. The eye test uses 20 pairs per set (sign test: 15 of 20 needed).
6. `st40` stays, last, on the same 2 clips.

**Check of the tightened limits (23:05, before any dose clip was finished).** Mild frozen grain on enph05hb and en_omar_2: fine +0.07, medium 0.00, stuck +0.01, boil -0.07. So grain just strong enough to reach +0.08 would still pass the numbers. Crawling grain is caught (boil +0.42). Therefore the numbers can only rule a dose out; enlarged stills and the difference pictures (dose minus `shift`) must show that the new detail belongs to the skin and lips and is not one fixed pattern. A rise in fine detail with no rise in medium detail is a warning sign (sharpening raises both: +0.15 and +0.09).

## Dose result (2026-12-25, 00:20): NO GO, the trick is dropped
Two clips (enph05hb, en_omar_2), means:
| | fine | medium | boil | stuck | stills |
|---|---|---|---|---|---|
| `shift` | 0.62 | 0.81 | 0.84 | +0.17 | smooth, airbrushed |
| `lie10` | 0.66 | 0.84 | 0.81 | +0.18 | no visible gain; too weak (+0.04, needs +0.08) |
| `lie20` | 0.89 | 1.06 | 0.67 | +0.22 | glassy chips beside the mouth and on the beard, at the same place in every frame; fails stuck, boil, medium and stills |
| `lie35` | 8.5 | 6.0 | 0.17 | +0.28 | picture destroyed |
| `st40` | 0.63 | 0.82 | 0.84 | +0.17 | same picture as 20 passes |
| `sharp` | 0.77 | 0.89 | 0.88 | +0.13 | same picture, slightly crisper edges; no new skin texture |

- No dose passes. The leftover noise turns into a fixed pattern, as the audit feared (all frames share one start noise). The 28-clip run is not made.
- **Softness is not caused by too few passes:** 40 look like 20. It is what the model paints.
- Follow-ups: P45 (doc 53), put the person's own fine skin texture back; P46 (doc 54), do 10 or 14 passes give the same picture for less time?
