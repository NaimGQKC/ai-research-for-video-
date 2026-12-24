# P43. Are the sudden jumps luck?

Written 2026-12-24, about 21:00, before generating and before looking at the P41 held-out scores.

**Question.** The model starts from random noise. If a sudden jump in the mouth area comes from an unlucky start, a new start removes it, and "make it, check it, redo only the bad moment" would work. If the jump comes back at the same moment, the cause is in the footage, the head movement or the sound, and redoing is wasted time.

**One change.** The random start: seed 1247 (P41 `shift` runs, exist) against seed 2024 (new). Everything else is the same: far example frame, moving borders, 20 passes, guidance 1.5.

**Clips.** 12 of the 28 P41 windows, 2 per person (6 people), drawn at random with seed 43 without looking at any score, so no "worst clips get better by themselves" effect. About 80 minutes on the graphics card. After them the owner's first 14.5 s with the new seed (about 28 minutes): one extra example, not part of the verdict.

**Measure.** The jump curve of `p41_practice.py` (frame-to-frame change of the made mouth area minus that of the real footage). In each clip and each seed: the three biggest jumps, at least 3 frames apart. A jump "returns" if the other seed has one of its own three within 2 frames. Counted both ways: 72 jumps from 36 pairs of places (the two directions are not independent). Chance level: the same count after sliding one curve around the other by every possible shift. Interval: people first, then clips.

**Verdict.**
- LUCK if at most 35 % return: then test redoing only the bad moment.
- NOT LUCK if at least 65 % return: stop best-of-N for flicker, look at footage, alignment and sound.
- Between: MIXED, reported as such; no build decision from this alone.
- Also reported, deciding nothing: correlation of the two curves; how much smaller the three biggest jumps are if the better of the two is taken (this shrinks by itself even for pure noise in the measure).

**Limits.** Two seeds, 3-second clips, a pixel measure that has not been checked against what people dislike. The two-seed answer says nothing about cheek shadows.

## Amendment 1, after the design audit and before generating (2026-12-24, about 20:55)
An independent audit said FIX FIRST (analysis only, the run list is right). Changes:
1. **The verdict now uses size, not the count of returning jumps.** The count sits near its ceiling (two versions of the same seed return only 0.67 to 1.00, because the third and fourth jump are often about equal). New measure: at each of a seed's three biggest jumps, the other seed's highest value within 2 frames, divided by the size of the jump; both ways; median per clip, then the mean over clips. **LUCK if at most 0.35, NOT LUCK if at least 0.65, and the 95 % interval must exclude the opposite bar; else MIXED.** The count is still reported.
2. **Both curves subtract the same real footage,** which makes them look alike by itself. The chance level now slides only the made curve and subtracts the unshifted real one. The correlation of the made curves alone is reported too.
3. LUCK would not prove that redoing one moment works: the start noise is one picture repeated over all frames, so a new seed changes the whole clip, and a splice may add its own jump. The follow-up would be a whole new take, or a tested splice.
4. 12 clips and two seeds are below the project's 30 items: whatever comes out is WEAK evidence.
5. The seed also changes the small random draws of the picture encoder (disclosed). The face alignment must be the same in both seeds (checked afterwards from the saved matrices).
6. A jump that returns is not always a fault: a mouth that opens fast on a word is right to jump.

## Amendment 2 (2026-12-24, about 21:00; the run has started, no new clip exists yet)
On practice clips the chance level of the size measure is 0.54, so LUCK "at most 0.35" could never happen. The size is therefore put on a scale from chance to identical: **left = (size - chance) / (1 - chance)**, from the means over clips. Same bars on that scale: LUCK at most 0.35, NOT LUCK at least 0.65, interval must exclude the opposite bar. Known answers: the same clip twice gives 1.00; same seed with fixed against moving borders gives 0.83 (4 clips).

## Result (2026-12-24, 22:50)
12 clips, 6 people, 72 jumps (two directions, not independent). Face alignment identical in both seeds.

| | value |
|---|---|
| LEFT (0 = chance, 1 = identical) | **0.99 [0.93, 1.02]** |
| jumps that return within 2 frames | 94 % (chance 26 %) |
| correlation of the two made movement curves | 0.99 |
| three biggest jumps, mean of the two takes / better take | 1.23 / 1.15 |

**Verdict by the rule: NOT LUCK** (weak evidence: 12 clips, two seeds). A new random start puts the same movements at the same moments. Best-of-N does not fix WHEN the mouth moves suddenly.

The new start did change the picture: mean difference in the mouth area 3 to 9 grey levels of 255, more than the change from one frame to the next (2 to 5). So the result is not "the seed did nothing" (`harness/eval/p43_check.py`).

**The larger finding is a flaw in the measure.** Real mouths move MORE suddenly than the made ones: mean of the three fastest frames 4.3 for the real footage against 2.8 for the made clips (same unit; 12 of 12 clips). And subtracting the real footage slid to a wrong moment gives a "jump score" as high as or higher than the right moment (1.64 against 1.27). So the biggest jumps are mostly ordinary fast lip movement for the new words, which of course returns with another seed. The score does not single out the faults people see.
- Withdrawn: "the twitches that are left" as a reading of the three biggest jumps.
- P41 keeps its border result (the extra movement at every 16th frame is not explained by speech). Its second number (three biggest jumps 1.39 to 1.15) must not be read as fewer visible twitches; `far` may score higher than `ls` partly because it opens the mouth more.
- What viewers named was a sudden change of SHARPNESS and of shadows. That needs its own measure, checked against their answers.

### Corrections after the result audit (2026-12-24, 23:10): SOUND WITH CHANGES
The verdict was recomputed independently and stands. My explanation was worded too strongly:
- Real mouths move about 40 % MORE overall, their fastest frames included. Measured against each curve's own median they are hardly more sudden (3.02 against 2.80, higher in 8 of 12 clips). "Move more suddenly" is corrected.
- The slid-footage comparison (1.64 against 1.27) says nothing about the lips: the difference comes only from cheeks and chin; on the lips there is none (2.41 against 2.42). Dropped as evidence.
- Better evidence, from the audit: the jumps sit where the lip area changes most (95th percentile), not where the head moves (42nd), and not at switches of the example frame (0.33, base rate 0.34). Four times stronger blur keeps the real movement higher (4.19 against 2.95), so camera noise and softness do not explain it.
- "Mostly ordinary lip movement" is an inference: a fault caused by the sound would also return with a new seed. What is shown: **the score cannot separate faults from fast speech.**
