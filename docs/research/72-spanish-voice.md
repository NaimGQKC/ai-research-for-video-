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
