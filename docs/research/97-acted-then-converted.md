# 97. An actor's take, turned into the person's voice (29 December 2026)

Rules written before any result.

## Trial 46
**Why:** doc 94, experiment 2. Real acting is what our copied voice lacks. In trial 27 this way passed the numbers, but the pitch was high (126 Hz) and the pace slow (161 words a minute), and nobody listened to it.
**Material:** the 30 "very excited" takes of trial 26 (10 English openings, 3 starts), spoken by a model that acts but is somebody else.

| way | what |
|---|---|
| now | the app's voice today: Qwen3, lively sample, same words and starts |
| vc0 | the acted take, converted by CosyVoice3 with the lively sample; nothing moved (control) |
| vp | the same, but before converting the pitch is moved to 113 Hz and the pace to 195 words a minute, take by take (pace at most 1.4 times) |

**Goes to the owner's ear if:** right takes at most 2 fewer than `now`; likeness at most 0.05 lower; middle pitch 100 to 125 Hz; melody wider than `now` with the whole 95 % interval above zero.
**Ear test:** two lines, `now` against the winner, under 30 s. The owner decides; numbers only open the door.
**Dropped if** the owner says it sounds acted or not like them.

## Results
| way | right takes | likeness, minus now (95 %) | melody width, minus now (95 %) | middle pitch | syllables a second | passes |
|---|---|---|---|---|---|---|
| now | 23 of 30 | 0.796 | 6.2 half tones | 110 Hz | 3.18 | |
| **vc0**, only converted | 26 of 30 | -0.033 (-0.051 to -0.014) | +1.6 (+0.4 to +2.7) | 124.85 Hz | 2.95 | **yes, pitch just under the limit** |
| vp, pitch and pace moved first | 17 of 30 | -0.040 (-0.059 to -0.021) | +1.9 (+0.9 to +2.7) | 123 Hz | 3.11 | no, words |

- Moving pitch and pace before converting was supposed to be the missing step. It is not: the converter sets the pitch by itself (acted takes at 108 to 194 Hz came out near 124), and the moved sound costs words. The control won.
- The word count of `now` is low because of two openings that the listener program writes differently each time ("Why build the tallest..."); the same for all ways.
- `vc0` is 7 % slower than today's voice. It needs two more model files (the actor and CosyVoice3) and a second run on the card.
- To the ear: `now` against `vc0`, two openings, blind.
- **Owner's verdict, 29 December, blind:** today's voice (B) over the acted one (A); A was "really bad and zesty". By the rule above: **dropped.** The melody was wider by the numbers and worse to the ear, so a wider melody is no goal by itself. One listener, two openings.
