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
