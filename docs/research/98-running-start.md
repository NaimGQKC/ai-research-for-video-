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
