# A Spanish voice that is the owner's and from Spain (28 December 2026)
**The owner:** wants the Spanish version going now; a new model is fine; knows many people who would use it. About `v17` (English): "really strong", but the opening is still "me like chill", and one word had the wrong tone for its meaning.

## What the search found
| Candidate | What it is | Licence | From an English sample? | Verdict |
|---|---|---|---|---|
| **Qwen3-TTS-1.7B-Castilian-Spanish** (Z3NN001, 27 December 2026) | our own voice model, retrained on filtered speech from Spain (CML-TTS, VoxPopuli) | Apache 2.0 | yes, by its page: th in 20 of 22 places against 8 of 22 for the original, one male voice, "a hint" | **test** |
| **Confucius4-TTS** (NetEase Youdao, August 2026) | made for speaking another language with the same voice, no transcript needed, mood copied | Apache 2.0 | yes, claimed for 14 languages; nothing about Spain | **test** |
| VoxCPM2-Castilian-Spanish (same author) | adapter for a voice the owner called "good", not "that's me" | Apache 2.0 | weak: 19 of 32 at best | only if the first two fail |
| pocket-tts Castilian | small Kyutai model | CC BY 4.0, behind a consent form | claimed | later, for a weak laptop |
| VoicePowered Spanish v1 | F5-TTS retrained for Spain | non-commercial | | out |
| Chatterbox Spain pack | used since doc 72 to build the sample | MIT | 0.47 | used already |

Two papers show how to take a foreign accent out without training: Accent Analogy Guidance (arXiv 2609.29123; subtracts the difference between a stranger speaking both languages; tested on one model of our kind, CosyVoice 2, with an unclear gain) and dual-reference guidance (arXiv 2610.29351; needs another kind of model). Neither has published code or tested Spain against Latin America. Kept for later.

## Trial 35, written before any take
Same 12 sentences and checks as doc 72, now 3 random starts, so 36 takes and 129 z/ce/ci places per way. Models at the sizes we would use (Qwen 6-bit).
| way | model | sample |
|---|---|---|
| B_boot3 | the present Spanish voice | made Spanish sample (`me_es`) |
| B_en | original model | the owner's English, control |
| E_en | Spain model | the owner's English (`me_both`, 30 s) |
| E_liv | Spain model | lively English (`me_lively`, 17 s) |
| E_print | Spain model | only the voice print of `me_both` |
| E_boot3 | Spain model | `me_es` |
| C_en | Confucius4 | `me_both` |

**A way goes to the owner's ear if** the th share is at least 0.70, all words are right in at least 33 of 36, and its likeness is above B_boot3 with the whole 95 % interval (bootstrap over the 12 sentences). Among several, the one with the highest likeness; within 0.02, the one with more melody.
**Known weakness:** likeness is measured against the owner's English; their real Spanish recording itself scores only 0.62 there. So likeness against that recording (13 s, calm) is reported too, without a rule. The th measure hears one sound only: no melody of Spain, no s, no j. The ear decides.

## Change of direction, same evening
**The owner:** each person speaks either English or Spanish in their own clip and makes videos in that language. So the sample is always the person's own Spanish. English to Spanish is not needed.

Dropped: the rest of trial 35 (E_en, E_liv, E_print, E_boot3, both Confucius4 ways; its 8 GB were never downloaded). Finished before the change: B_boot3 th 0.86, words 35/36, likeness to the English recordings 0.645; B_en th 0.01, words 12/36, 0.796. Known already from doc 72: with a computer voice from Spain as sample the present model gave 0.95. That was a clean studio voice, not a person in a room.

## Trial 36, written before any result: real people from Spain
Question: does the present English set-up work as well in Spanish when the person speaks Spanish, and does the Spain model add anything?
- **Part 1, the owner:** their Spanish voice note (13 s, calm) as sample. R_base = present model, R_spain = Spain model. 12 sentences, 3 random starts.
- **Part 2, other people:** free videos (Wikimedia Commons, licences noted), only people heard to speak with the accent of Spain (z/ce/ci as th in their own clip). One stretch of 10 to 20 s with one voice as sample; likeness is measured against a different stretch of the same person. Same 12 sentences, both models. Private: words they did not say stay on this laptop.

**Works in Spanish if**, per person: th share at least 0.80, all words right in at least 33 of 36 (12 of 12 sentences with best of 3), and likeness to their own other speech no lower than 0.75. For comparison, the English copy of the owner scores 0.81 to 0.88.
**The Spain model replaces the present one only if** it is better in likeness or th over all people with the whole 95 % interval above zero and worse in neither.
**Weak points known now:** few speakers, so this can show failure but not prove it works for everybody; part 1 has no second Spanish recording of the owner, so its likeness (`like_es`) is against the sample itself and reads too high.

## Trial 36, result
Two other people passed the accent check of their own clip: Santiago Navarro (CC BY-SA 4.0; 17 of 22 places) and Silvia Leal (CC BY 3.0; 24 of 27). Five other clips were left out (not from Spain, a computer voice, or too few clear th sounds). For each: 11 to 15 s as sample, 55 s of their other speech for the likeness. Their real sample scores 0.93 against that other speech: the ceiling. 12 sentences, 3 starts, 36 takes per line.

| person, model | th | all words right | best of 3 | likeness | stopped at once |
|---|---|---|---|---|---|
| Silvia, present | 0.87 | 36/36 | 12/12 | 0.790 | 0 |
| Silvia, Spain model with transcript | 0.29 | 3/36 | 3/12 | 0.638 | 10 |
| Silvia, Spain model, voice print | 0.74 | 33/36 | 12/12 | 0.666 | 0 |
| Santiago, present | 0.72 | 35/36 | 12/12 | 0.737 | 0 |
| Santiago, Spain model with transcript | 0.60 | 15/36 | 9/12 | 0.613 | 3 |
| Santiago, Spain model, voice print | 0.68 | 33/36 | 12/12 | 0.518 | 0 |
| owner, present | 0.81 | 29/36 | 12/12 | (0.741 against the sample itself) | 0 |
| owner, Spain model with transcript | 0.01 | 0/36 | 0/12 | | 35 |
| owner, Spain model, voice print | 0.79 | 31/36 | 12/12 | (0.387 against the sample itself) | 0 |

- **The Spain model is not better: likeness is lower for all** (voice print against present: Santiago -0.219, -0.254 to -0.179; Silvia -0.124, -0.138 to -0.110) and th is not higher anywhere. The present model stays. With a transcript the Spain model often stops at once; its author only shows it with the voice print, which is how it works here too. Packing checked: the same fault from the unpacked files, and normal speech from an English sample.
- **The present model against the pass rule** (th 0.80, words 33/36, likeness 0.75): Silvia passes all three. Santiago passes words, misses th and likeness (0.737). The owner passes th, misses words (29/36); likeness cannot be judged. So by the rule written before: **one of three passes fully, no person fails badly.** Every sentence had at least one take with all words right, and the app makes several takes and keeps a right one.
- Seen afterwards, not part of the rule: Santiago's own real speech gives 0.77 on the same th measure, so a fixed 0.80 asks more of the copy than of the person. A next trial should compare with the person's own share.
- **A fault found:** the app compared Spanish takes with the owner's English recordings. Now a story with its own Spanish sample is compared with that sample.
- Weak: two outside speakers, one of them a trained speaker; sentences short; no ear yet.


## The owner's ear on `v18es` (28 December, about 22:00)
"Sounds good enough. I would post this. It feels like my voice. I like it." So the Spanish voice is settled for the owner: present model, own Spanish recording. No wrong word was named. Technical: all kept lines right, Spain share 1.00, likeness to the own sample 0.68 to 0.73, 232 words a minute (our own limit is 200), sync offset +1. Open: more speakers from Spain. Next order: time and compute (doc 87).
