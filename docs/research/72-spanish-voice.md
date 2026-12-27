# P69. Spanish that sounds like Spain

Written 2026-12-27, evening, before the first test sentence was made.

**What we knew.** Trial 1 (doc 58): the owner heard a Mexican accent (CosyVoice) and "an English person speaking Spanish" (Qwen). Both were given a sample of the owner speaking **English**. No Spanish recording of the owner exists.

**Questions**
1. Does Qwen keep a Spain accent when the sample itself is Spanish from Spain? (The normal case for a Spanish customer.)
2. Can an English sample be enough? Ways: a) as in trial 1, b) Qwen with only the voice print of the sample, not its sounds, c) Chatterbox with its Spain pack (MIT), d) two steps: Spanish from Spain spoken by any voice, then changed into the owner's voice.

**Measure of the accent, new.** In Spain *z, ce, ci* are said like English *th*; in Latin America like *s*. A sound recogniser (wav2vec2 with phonetic letters, Apache 2.0, used for testing only) writes down what it hears; we count how many of the z/ce/ci places are heard as *th*. It sees only this one sound: it cannot hear melody, *s* or *j*. **Check of the measure first:** the three Spain voices and the Mexican voice from the December tests. It is used only if Spain is at least 0.7 and Mexico at most 0.2.
**Also measured:** words right (Whisper small, Spanish), likeness to the owner (CAM++, as for English).

**Set:** 12 sentences with 3 or more z/ce/ci places each, about social posts and homes, every way the same sentences and seed. So 36 or more places per way.
**Goes to the owner's ear** if *th* is at least 0.7, at least 11 of 12 sentences have the right words and likeness is at least 0.60 (the gate used for English). The ear decides, not these numbers.
Practice data; no claim beyond these voices.

## Added on the way (27 December, before their scores)
- *chat_g0, chat_g2*: Chatterbox with less guidance; its makers advise 0 when sample and text differ in language.
- *boot*: the sample is our own output of way d. Sentences outside the test set.
- *boot2*: the sample is made of four Spanish sentences by the Spain pack, chosen by the checker for accent and likeness. Sentences outside the test set. Because the checker picks the sample and also scores the result, only the owner's ear can confirm it.
- Words: the listener writes "doce" as "12"; digits now count as the word (`p69_table.py`).

# Results (27 December, 21:10). 12 sentences, 43 places, one take each
**Check of the measure:** a voice from Spain 0.98 (42 of 43), a Mexican voice 0.14. Usable, by the rule set before.

| Way | heard as *th* | sentences with all words right | likeness to the owner |
|---|---|---|---|
| Qwen, English sample (as in trial 1) | 0.00 | 2 of 12 | 0.80 |
| Qwen, voice print only | 0.37 | 11 | 0.69 |
| Qwen, sample from Spain (another voice) | **0.95** | 11 | 0.24 |
| ... then CosyVoice into the owner | 0.63 | 10 | 0.68 |
| ... then OpenVoice tone colour | 0.86 | 11 | 0.42 |
| Chatterbox Spain pack, English sample | 0.47 | 7 | 0.77 |
| ... guidance 0.2 / 0 | 0.53 / 0.30 | 9 / 10 | 0.76 / 0.80 |
| Qwen / Chatterbox on our first good result (*boot*) | 0.70 / 0.70 | 12 / 10 | 0.63 / 0.64 |
| **Qwen on the four best sentences (*boot2*)** | **0.84** | **12** | **0.64** |
| Chatterbox on the same | 0.28 | 8 | 0.67 |

**Answers.** (1) With a sample in Spanish from Spain the accent stays, 41 of 43; the sample was a clean synthetic voice, not a phone recording of a real person. (2) From an English sample alone the accent is lost completely. The chain English sample -> Spain pack -> pick the best sentences -> Qwen passes all three gates with the best accent (*boot* with Qwen passes too, just: 0.70). It goes to the owner's ear.
**Limits:** one take each, 12 sentences, tried ten ways and took the best, so expect a little less on new sentences. Likeness 0.64 is well below English (0.75 and up). The measure hears only *z, ce, ci*.

## Fourth round, written before the result: a real Spanish recording of the owner
A phone voice note of 18 s; 13 s of it are used (names left out). Same twelve sentences, same measures, same limits. `qwen_real`: this sample alone. `qwen_mix`: the same followed by the made sample of `qwen_boot2`. The new way is taken when it keeps every word right in at least as many lines, says at least 0.70 of the th places and is not less like the owner than `qwen_boot2`. Known before: the real Spanish recording itself scores only 0.62 on the likeness measure (which compares with their English), so 0.64 was already the ceiling and this measure cannot tell the ways apart up there; the owner's ear decides.

## Owner's ear on `qwen_boot2` (27 December, night)
"yes it sounds like my voice kinda, he just sounds sad and chill". Measured afterwards (pitch span in semitones): the English sample 12.1, the made Spanish sample 5.3, the phone note 3.3; what is spoken from them: `qwen_boot2` 5.9, `qwen_real` 4.2, `qwen_mix` 7.0. So the voice copies the mood of its sample, and we had chosen a flat one.

## Fifth round, written before the result: a lively Spanish sample
`qwen_boot3`: as `qwen_boot2`, but from the lively English sample, with excited sentences and half of them with stronger emotion; chosen by melody among clips with every word right, 3 of 4 th places and likeness 0.70. Taken when the melody is at least 2 semitones above `qwen_boot2` (so 7.9 or more), th places at least 0.70, every word right in at least 11 of 12 lines, likeness not more than 0.04 lower. Then the owner's ear.

**Results of rounds 4 and 5** (one take per sentence): melody `qwen_boot2` 5.9, `qwen_real` 4.2, `qwen_mix` 7.0, `qwen_boot3` 6.6. `qwen_boot3` **fails** its own rule (7.9 asked). Th places 31 of 35 in the ten sentences scored (two were cut off by a time limit), all words right once numbers are read the same way, likeness 0.65. `qwen_real` is less like the owner (0.47) and flatter: 13 s of calm speech are a poor sample. `qwen_mix` has melody but loses likeness (0.58). Only three excited sample sentences kept the accent: strong emotion often turns z and c into s.

A thing I had overlooked: the English voice also has only 5.7 with one take (doc 67); it became lively by keeping the liveliest of four. That step was missing in Spanish.

## Sixth round, written before the result: the liveliest of four, on the script of the Spanish video
Five lines, both samples (`boot2`, `boot3`), the maker's own selection (words right, th at least 0.7 or the best there is, likeness at least 0.60, then the most melody). The sample with the higher mean melody is used if its mean th share is not more than 0.1 lower; five lines are few, so this only chooses what the owner hears, it proves nothing.

**Result of round 6** (four of five lines; the fifth failed the word check with both samples, "una así" runs together, and was reworded): melody of the kept takes 10.1 with `boot3`, 8.0 with `boot2`; th share 1.0 in every take of both. `boot3` is now the Spanish sample (`voice/ref/me_es.wav`). Two of the four `boot3` averages lean on one very lively line (15.0); without it 8.4 against 7.4. About half of the takes fall under likeness 0.60 or miss a word, so Spanish needs up to eight tries a line where English needs four or five.

**First finished Spanish video** (`social/v13es`, 27 s, 7 passes, free face finder): sync 7.03, offset +1 (English `v12f` 7.35, +1); 913 s from recorded lines to file, the voice made before that. Stills looked at by me: captions, accents and numbers right, no new fault. Speech is fast, 225 words a minute (our checklist wants 150 to 200, a rule made for English). Sent to the owner; answer open.
