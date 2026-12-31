# Stress the right word (31 December 2026)
**The owner:** the voice does not always get "the sense of the word, so how it should enunciate the word". Wanted: the voice "to the next level", and a real difference for heavyweight.

## What others found
| Source | What it says | Can we use it? |
|---|---|---|
| [CAST, April 2026](https://arxiv.org/abs/2604.10580) | From the text alone, language models reliably find the word to stress; voice models often fail to do it | Fits our plan: a language model names the word, something else makes sure that it is stressed |
| [WhiStress](https://huggingface.co/slprl/WhiStress), Interspeech 2025 | Hears which words are stressed (Whisper small plus 43 MB) | CC BY-NC: for tests only, never in the app |
| [StressTest](https://huggingface.co/datasets/slprl/StressTest) | 101 sentences, each said by an actor with at least two different stresses | CC BY-NC: for tests only |
| [WordVoice, July 2026](https://arxiv.org/abs/2607.06461) | A voice model with length, pause, loudness, pitch and tone set per word | Licence and size not checked yet |
| Our trial 34 (doc 85) | One word lifted by hand in pitch, loudness and length: small gain by design, never heard by the owner | Fallback |

## Three questions, in this order. Written before any result
**A. Can we hear the stress ourselves?** Own measure, no foreign model: per word its pitch peak, loudness peak and length per letter group, each against the rest of the line, equal weights (weights are not fitted on StressTest, its licence forbids commercial use).
Test: all pairs in StressTest with the same sentence and a different stressed word. Right = the measure says that word 1 stands out more in recording 1 than in recording 2, and the other way round for word 2, summed.
**Passes** with at least 85 % of the pairs right and the lower end of the 95 % interval (bootstrap over sentences) at 75 % or more. Chance is 50 %. At least 80 pairs.

**B. Do our own tries differ?** Tries already on disk, words right, lines with at least 6 tries; at least 30 lines. The word that should stand out is named by the local writer model, which sees the whole story and never the sound.
Counted: how often the named word is the one that stands out most, for a random try and for the best of 4, 8 and 16 tries (drawn at random from what is there).
**Picking is worth building if** best of 8 has the named word on top in at least 25 points more lines than one random try. **If even best of 8 stays under 60 %**, more tries are not the answer and the voice must be steered (question C).
Control: the same count for a random other content word of the line. If that rises as much, we only pick livelier tries, not righter ones; the difference between the two is the real gain.

**C. Can the voice be steered?** Only if B says so. Ways without training: capitals, commas around the word, a split line, a recording that stresses strongly as the sample, the lift by hand of trial 34.

**Then the ear.** The owner decides: at most 30 s of sound, same words, picked as now against picked by stress, order hidden.

## Result A (31 December 2026): passes

218 recordings of 101 sentences from StressTest, 133 pairs where the same words are stressed differently. "Right" = our measure says which of the two recordings stressed which word. Run: `harness/eval/p97_stress.py`.

| Measure | Pairs right (95 %) | The word that stands out most is a stressed one |
|---|---|---|
| pitch, loudness and length together | 99.2 % (97.5 to 100) | 56 % (chance 19 %, always the last word 24 %) |
| loudness only | 97.0 % (93.7 to 99.3) | 67 % |
| length only | 95.5 % (91.6 to 98.5) | 48 % |
| pitch only | 78.9 % (71.3 to 86.2) | 34 % |

The pass rule was 85 % with the lower limit at 75 %. **Passed.** Two limits: these are an actor's clear readings, so our own takes will differ less; and picking the stressed word out of a single recording is much weaker (56 to 67 %) than telling two readings apart. Next: B.

**B, details fixed before the run:** sentences with at least 6 tries the word check passed (identical files counted once). The writer model gets the whole story and the sentence and answers with one word; a sentence whose answer is not one of its words is dropped. The "picked" try is the one where the named word stands out most (its score minus the best other word's), so best of N has the named word on top exactly when any of the N does; with fewer than N tries, all are used. Chances for N are computed exactly, not drawn. Control word: one random other word that is not a small word (the, and, I, el, que...).

## Result B (31 December 2026): picking fails

28 sentences (6 Spanish), about 10 tries each. Run: `harness/eval/p98_tries.py`.

| Tries to pick from | Named word stands out most | Control word |
|---|---|---|
| 1 | 6.6 % | 20.4 % |
| 8 | 23.4 % (9 to 40) | 49.5 % |

The rule needed a gain of 25 points; it was 17, less than the control's 29. Best of 8 stays far under 60 %, so: steer the voice (question C).

Looked at afterwards, so only a hint: on the named word's own score, best of 8 is 0.62 above an average try (control word 0.55). In StressTest an actor's stressed word scores 0.96 higher than the same word unstressed. Picking by that score may still be audible; only the ear can say.

**C, fixed before the run.** Single sentences of 4 to 20 words from the same lines, at most 45; the writer names the word. Four ways, 4 tries each with the same seeds: as written; the word in CAPITALS; commas around the word; "..." before the word. The app's own voice and sample. Measured: the named word's score (against its own sentence), averaged over the tries the word check passes, minus the same for "as written".
**A way works** if it lifts the score by at least 0.48 (half the actor's difference), the lower end of the 95 % interval is above 0, and the share of tries with right words falls by no more than 5 points. The control word's change is reported.

## Result C (31 December 2026): no way reaches the bar alone, commas come closest

45 single sentences (10 Spanish), 4 ways, 4 tries each: 720 takes, 639 with right words. Run: `harness/eval/p99_steer.py`.

| Way | Named word's score against as written (95 %) | Control word | Right words (as written 88 %) |
|---|---|---|---|
| capitals | +0.18 (+0.07 to +0.29) | +0.05 | 88 % |
| commas around the word | +0.41 (+0.30 to +0.53) | +0.06 | 87 % |
| "..." before the word | +0.24 (+0.14 to +0.33) | +0.07 | 92 % |

The pass rule was +0.48. **All three fail it.** All three act on the named word and hardly on the control. With commas the gain is in pitch (+0.32) and loudness (+0.33) as well as length (+0.59, partly the pause).

Looked at afterwards: commas **and** keeping the best of 4 by the named word's score gives +0.92, near the actor's 0.96. That is selected on the same measure that judges it, so it is not proof. Blind ear test made: 3 random English sentences, a normal try against commas and best of 4, 23 s, order hidden. Waiting for the owner.

Also seen: the local writer's program stopped by itself after a few dozen questions in a row (no message in its log). The app asks only a few at a time; not looked into.

## The ear (31 December 2026): no real gain

Owner, blind, 3 pairs: pair 1 the normal try was better (the steered one "stressed it in a weird way"), pair 2 little difference, pair 3 the steered one was better. One each and a tie. **Not built into the app.** Three pairs is weak evidence, but a way that can sound weird must win clearly to go in by itself. The measure rose and the ear did not agree: do not use this score to judge stress on its own.
