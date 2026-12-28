# The opening line is the flat one (28 December 2026)
**The owner on `v15` (haunted house):** "100 % would post", the voice "definitely sounds like me talking normally"; but they talk "in a more excited way to engage the audience", about 60 % there. The pictures were "a little bit too much". The clothes change is dropped for good: whoever wants another look uploads another clip.

## Where is the missing part? (`harness/eval/voice_gap.py`, medians)
| | n | pitch span (semitones) | strongest syllable above the middle one, loudness (dB) | same, pitch (semitones) | middle pitch |
|---|---|---|---|---|---|
| real recordings, pieces of 5 s | 20 | 6.1 to 12.4 (middle half) | 2.25 to 2.96 | 1.6 to 2.8 | 105 to 117 Hz |
| `v15`, all lines | 6 | 8.8 | 3.4 | 2.8 | 113 Hz |
| `v16`, all lines | 5 | 8.3 | 3.1 | 1.9 | 113 Hz |
| **opening lines of 27 videos** | 27 | 7.4 | **2.2** | **1.4** | 119 Hz |
| `v14`, rejected | 5 | 9.2 | 2.0 | 3.1 | 146 Hz |

The body of a story moves like the owner; the opening does not stress anything. A likely reason: the model starts every line cold, and the opening is one short statement with nothing before it.
**Weak:** the 27 openings include a few reused ones, and lines differ in length from the 5 s pieces. A direction, not a proof.

## Trial 34, written before any take
16 opening lines of finished stories, 4 random starts, 64 takes per arm, sample `me_lively`.
| arm | what |
|---|---|
| n | the line alone, as now |
| p | the line spoken right after a run-up, "Wait, this is actually crazy.", which is cut off afterwards |
| w | the n takes with one word per line lifted (chosen beforehand): pitch up to 3 semitones, 3 dB louder, 12 % longer (Praat) |

**Score L:** mean of three z values (pitch span, loudness stress, pitch stress) against the 20 real pieces; 0 = the owner's average.
**p or w passes if** its words are right in at most 3 takes fewer than n, mean likeness is at most 0.05 lower, its middle pitch (median) is 100 to 130 Hz, and L is above n with the whole 95 % interval (bootstrap over the 16 lines). For w the gain in L is by design and proves nothing.
**Then the ear:** one pair, the same opening line, under 10 s, blind. L is not a goal by itself: an energy score has misled us before (doc 79).

## Trial 34, result (`results/voice_trial34.txt`)
| arm | words right of 64 | likeness (lowest) | L | L minus n (95 %) | middle pitch | passes |
|---|---|---|---|---|---|---|
| n, as now | 55 | 0.822 (0.68) | -0.39 | | 112 Hz | base |
| p, after a run-up | 58 | 0.805 (0.69) | -0.26 | +0.13 (-0.06 to +0.30) | 114 Hz | **no**, the interval includes zero |
| w, key word lifted | 54 | 0.822 (0.67) | -0.24 | +0.15 (+0.03 to +0.29) | 114 Hz | yes, but the gain is by design and small; not heard, not used |

Seen afterwards, so hints only:
- Openings are indeed below the owner's average (0) in this set too. "There's a house in New York that's legally haunted" is the flattest of the 16 (-1.35).
- Only about 22 % of the differences belong to the sentence; the rest is luck between takes. The best of four right takes already reaches +0.23. So more takes help more than either trick.
- Several "wrong" words are the checker mixing up "a" and "the", or "estate" and "state"; the same for all arms.

**Now in `voice_lines.py`:** 12 takes for opening lines, every second one with the run-up (for variety, not because it won), and the take with the highest L among those with right words, likeness of at least 0.75 and a middle pitch within 15 % of the person's own. First use (`v17`): L 0.9 against -0.6 for the first take, 99 s for one line. Choosing by L makes L high by design; only the owner's ear can say whether it sounds more excited.
**Departure from the plan:** no separate blind pair. The owner is tired of comparisons, so the new opening goes to them inside a finished video, with one question. That is weaker evidence.

## The edit: calmer
`v15` had 7 picture moments, some of 1 s, and 3 loud effects. New rule in `check.py` and `write.py`: at most 5 picture moments, none under 1.5 s, at most 2 loud effects. `write.py` now also asks for the story shape of doc 81 and sends a script back that breaks it. Tested on one good and two bad drafts; the writer itself still waits for the owner's sign-in.

## First video with both changes (`v17`, 28 December, evening)
Home-listings story of `v16`: same lines b to e, new opening, 4 picture moments instead of 6, face 64 %. Made in 471 s plus 99 s for the opening (lips 397 s). Lip sync, whole video: 7.08 at +1 frame, against 8.21 for `v16`; the opening alone 7.63 against 6.54, the ending 7.18 against 7.56 (one pair each, other stretch of footage, so no conclusion). Checker flags: four separate face moments instead of five (the calmer edit joins them), one pause of 0.80 s, 202 words a minute. Sent to the owner with one question: does the opening sound like them when they hype something?

**The owner's ear (28 December):** the video is "super strong", but the opening still "sounds like me like chill", and one word had the wrong tone for its meaning. The score L rose; the excitement they want did not arrive. L is kept for picking among takes, not as a measure of excitement.
