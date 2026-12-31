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
