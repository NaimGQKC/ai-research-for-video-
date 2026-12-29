# 90. A livelier Spanish voice, and training the voice once per person (29 December 2026)
**The owner:** the Spanish note is them speaking. Reading the text for every video is too hands-on, and many people have no good microphone, so the own recording (doc 89) stays an extra. Training once per person from a short sample may make the big difference. Think about every step that can still get better.

This changes the earlier rule "no own model training": it was about building our own model; this is a small add-on to the present model, made once per person from the recordings they already sent.

## Trial 40, written before any take: is the calm note the reason for the calm voice?
Present model, 8 Spanish sentences, 4 random starts, 32 takes a way. Only the sample changes:
| way | sample |
|---|---|
| es | the Spanish note alone (13 s), as now |
| en_es | lively English (17 s), then the Spanish note |
| es_en | the Spanish note, then lively English |
| st | the Spanish note with its melody stretched 1.6 times around its middle pitch (Praat), nothing else changed |

Measures: words right, th share of Spain, melody (pitch span), middle pitch, likeness to the Spanish note and to the English recordings.
**A way goes to the owner's ear if** the pitch span is above `es` with the whole 95 % interval (bootstrap over sentences), words right in at most 2 takes fewer, th share at least 0.80 or no lower than `es` minus 0.05, middle pitch within 15 % of the note, and likeness to the note at most 0.05 lower. Likeness to the note favours `es` by design.
**Then the ear:** inside a finished video, one question.

## Trial 40, result: yes, and stretching the melody of the sample cures it for free
| way | words right | th share | pitch span | minus `es` (95 %) | middle pitch | like the note | like the English recordings |
|---|---|---|---|---|---|---|---|
| es, as now | 31/32 | 0.84 | 4.73 | | 103 Hz | 0.694 | 0.415 |
| en_es | 27/32 | 0.86 | 4.44 | -0.30 (-0.97 to +0.43) | 102 Hz | 0.665 | 0.428 |
| es_en | 30/32 | 0.77 | 6.42 | +1.68 (+1.01 to +2.38) | 113 Hz | 0.508 | 0.593 |
| **st** | **31/32** | **0.84** | **6.06** | **+1.33 (+0.79 to +1.77)** | **106 Hz** | **0.659** | 0.423 |

**`st` passes every rule** and goes to the owner inside a finished video. `en_es` fails (no more melody, words lost); `es_en` fails (accent and likeness to the note). The last thing in the sample decides the manner: English last gives the English manner and part of its accent.
Weak: one person, one factor (1.6), and more pitch movement is not the same as sounding excited. The likeness of all ways is measured against a calm note, so a drop of 0.035 is expected even for the real person when livelier.
Praat (used for the stretching) is GPL; fine for research, and for the app it can be replaced by a freely licensed pitch tool.

## Trial 41, written before any training: one small add-on per person
Add-on (LoRA) on the speaking part of Qwen3-TTS 1.7B Base, trained on this laptop. Material: what the owner already sent, about 104 s of different speech (first written as 70 s, corrected before the first training). **Held out, never trained on:** one piece of about 10 s from each of the two English recordings (first plan: also 4 s of the Spanish note, dropped because that note is only 13 s).
- Known risk from a report with 21 min of speech (QwenLM/Qwen3-TTS issue 343): short lines and openings became unstable, sometimes another timbre. We have about 12 times less. Short lines are therefore part of the test.
- Compared: base with sample (now), tuned with sample. 12 sentences (6 English, 6 Spanish, a third of them under 6 words), 3 random starts, 36 takes a way.
**Passes if** words are right in at most 2 takes fewer, likeness to held-out speech is higher with the whole 95 % interval above zero, no more takes under 0.60 likeness than before, and the pitch span is no lower. Time and peak memory of the training are written down: it must fit in 8 GB and take under 30 minutes.

## Trial 41, training log
| run | what | held-out error (which sound + finer sounds) | time, peak memory |
|---|---|---|---|
| base | | 1.427 + 5.671 | |
| 1 | rank 16, step size 1e-4, everything | never better than the base; own pieces learned by heart after 100 steps (0.02 against 2.36 held out) | 625 s, 8.1 GB (too much) |
| 2 | rank 8, 2e-5, everything | 1.333 + 5.603 at step 30, worse again after 40 | 61 s, 6.4 GB |
| 3 | same, only the main part | 1.330 + 5.598 at step 30 | 64 s, 5.8 GB |
| 4 | same, only the part for the finer sounds | 1.427 + 5.620 at step 24 | 50 s, 5.8 GB |

So 82 s of speech teach something that holds on unheard speech, for about 30 gentle steps; after that it is memorising. The best step was chosen on the two held-out pieces, so their error is a little too kind.
**Seen on the way:** the official training script ties the finer sounds of a moment to the model's state after that moment's main sound; when speaking, the program uses the state before it. On our base model the second fits real speech better (5.66 against 6.68). We train with the state before. Whether this explains the unstable openings in issue 343 is a guess.

## Trial 41, result (12 sentences, 3 starts, 18 takes a language; sample: a 16 s piece of the English video, or the Spanish note)
| way | English: words | likeness to held-out speech, minus base (95 %) | melody, minus base (95 %) | Spanish: words | likeness to the note, minus base (95 %) |
|---|---|---|---|---|---|
| base | 16/18 | 0.502 | 5.9 | 14/18 | 0.654 |
| both parts, full strength | 12/18 | +0.102 (+0.065 to +0.136) | -0.6 (-2.0 to +0.7) | 15/18 | +0.026 (-0.003 to +0.052) |
| both parts, half | 18/18 | +0.083 (+0.045 to +0.119) | +0.8 (-0.6 to +2.0) | 15/18 | +0.022 (-0.029 to +0.071) |
| finer sounds only, full | 16/18 | +0.114 (+0.086 to +0.135) | -0.3 (-0.9 to +0.4) | 14/18 | +0.017 (-0.039 to +0.070) |
| **main part only, half** | 16/18 | **+0.119 (+0.069 to +0.169)** | **+1.6 (+0.6 to +2.7)** | 15/18 | +0.023 (-0.012 to +0.060) |

Training helps in English and does little in Spanish, where there are only 13 s to learn from. Lines of one second give low likeness for everybody; the measure is unreliable there.
**Not proof yet:** four versions were tried and the best one is named here, on 18 takes a language, and with a weaker English sample than the app uses.

## Trial 43, written before any take: does it hold with the app's own samples?
Ten new English and ten new Spanish sentences, 3 starts, 30 takes a language. Samples: `me_lively` and the widened Spanish note. Two ways only: base against "main part only, half". **Passes, per language, if** words right in at most 2 takes fewer, likeness higher with the whole 95 % interval above zero, melody not lower by more than 0.5 semitones. The English sample may overlap the held-out pieces; it is the same for both ways.

## Trial 43, result: Spanish passes, English fails
| | words right | likeness | minus base (95 %) | melody, minus base (95 %) |
|---|---|---|---|---|
| English, base | 30/30 | 0.794 | | |
| English, trained | 27/30 | 0.793 | -0.001 (-0.019 to +0.015) | +0.2 (-1.6 to +1.6) |
| Spanish, base | 21/30 | 0.636 | | |
| **Spanish, trained** | **25/30** | **0.679** | **+0.043 (+0.024 to +0.061)** | -0.2 (-0.8 to +0.5) |

- **English: dropped.** The gain of trial 41 (+0.119) came from testing with a weak sample. With the good sample of the app nothing is left, and 3 more takes have a wrong word. A good sample does the same job as training.
- **Spanish: used** (`tuned-SAMPLE.gguf`, picked up by itself). Limits: the likeness is measured against the same 13 s note that is the sample and part of the training, so it is partly circular; there is no other Spanish recording of the owner. The words are not circular, but 25 against 21 of 30 can be chance.
- So "training per person is the big difference" is **not** confirmed. It is a small help where the sample is poor or short.
