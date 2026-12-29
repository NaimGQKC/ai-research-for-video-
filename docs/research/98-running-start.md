# 98. A running start for every line (29 December 2026)

Rules written before any result.

## Trial 47
**Why:** doc 94, experiment 4. Today every line is spoken on its own, so the voice cannot know how the last one ended. In trial 40 the last thing in the sample decided the manner. HeyGen keeps a finished take as "anchor".
**Way:** `now`: sample alone. `ctx`: sample, a quarter second of silence, then the chosen take of the line before; its words are added to the sample's text. Everything else is the same: model, starts 1 to 3, pace rule. The first line of a story is shared. Chosen take = right words, highest likeness.
**Material:** six English stories: v12, v15, v16, mall, baker, coach; all lines after the opening.
**Goes to the owner's ear if:** right takes at most 2 fewer in 30; likeness at most 0.05 lower on average; and no drift: the last line of the stories against the second loses at most 0.03 more than in `now`.
**Looked at, decides nothing:** melody width, pitch jump between neighbouring lines.
**Ear:** the same three lines of one story in a row, both ways, blind, under 30 s. Question: which one sounds like one person telling one story?
**Dropped if** the owner hears no difference: it makes the lines depend on each other, and changing one line gets harder.

## Results
| way | right takes | likeness, minus now (95 %) | melody width | last line minus second | pitch jump | passes |
|---|---|---|---|---|---|---|
| now | 64 of 78 | 0.840 | 7.48 | +0.014 | 1.7 half tones | |
| ctx | 67 of 78 | 0.608: -0.232 (-0.265 to -0.200) | 7.48, no change | **-0.164** | 1.7 | **no** |

- The voice drifts away from the person with every line, in all six stories (worst line 0.36), although the real sample stays in front. A copy of a copy loses the person; trials 31 and 32 said the same. Middle pitch falls from 113 to 100 Hz.
- It also brings nothing we can measure: same melody width, same pitch jumps. Not sent to the owner. Closed.

## Trial 48: the whole story in one go, then cut (rules written before any result)
**Why:** the third way of doc 94, experiment 4. It gives every line its context without copying a copy.
**Way:** `one`: opening and all lines as one text, sample as today, starts 1 to 3; cut at the quietest point between the lines with our word times. Compared with `now` of trial 47, line by line, same stories.
**Goes to the owner's ear if:** right takes at most 2 fewer in 30; likeness at most 0.05 lower; last line against second at most 0.03 worse than `now`.
**Ear:** as in trial 47.
**Known price:** one wrong word costs a whole new take. If it wins, single lines can still be changed the present way.

## Results of trial 48
| way | right takes | likeness, minus now (95 %) | melody width | last line minus second | pitch jump | passes |
|---|---|---|---|---|---|---|
| now | 64 of 78 | 0.840 | 7.48 | +0.014 | 1.7 half tones | |
| one | 67 of 78 | 0.761: -0.079 (-0.093 to -0.064) | 7.14, no clear change | -0.071 | 1.4 half tones | **no**, likeness and drift |

- Even inside one take the voice walks away from the person, slower than in `ctx`. A fresh start from the real recording for every line is what keeps it them.
- The joins are a little smoother (1.4 against 1.7 half tones), the melody is not livelier. 18 stories took 307 s, 17 s for one story: speed would have been fine.
- Not sent to the owner. **Experiment 4 of doc 94 is closed: line by line stays.** Careful: "likeness" here is one program's judgement, and longer files may score differently by themselves; the cut lines had the same length in both ways.
