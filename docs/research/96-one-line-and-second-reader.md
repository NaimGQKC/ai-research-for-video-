# 96. Change one line; a livelier second reader; a sound finish (29 December 2026)

Rules written before any result.

## P96. Change one line of a finished video
**Why:** half of the bad HeyGen reviews we read are about paying for mistakes (doc 95). Until now one new word made us draw every face again.
**Way:** lines that stay keep their voice, their word times and their drawn faces; only the changed line is spoken and drawn, on footage that no other part uses. "Say it again" uses other random starts than before.
**Pass:** (1) voice files and faces of all other lines are the same files, byte for byte; (2) `check.py` finds nothing new; (3) at most half the time of the whole video; (4) sync score of the new part within 1.0 of the old video's.

## Trial 45. dots.tts as a second reader
**Why:** doc 94, experiment 1. **Way:** sentences, samples and random starts of trial 43 (10 English, 10 Spanish, 3 starts), sample cut to about 10 s as its makers advise, all settings as delivered.
**Goes to the owner's ear if**, per language: at most 2 fewer right takes than our present voice, likeness at most 0.05 lower, middle pitch 100 to 125 Hz, and a wider melody with the whole 95 % interval above zero.

## Trial 44. Sound finish
**Way:** finished lines: now / equaliser, gentle compressor and de-esser / the same and 1.07 times faster. Same loudness. No measure can decide this; the owner hears it once, at most 30 s.
**Dropped if** the owner hears no difference.

## Results

### Trial 45: dots.tts fails in both languages
30 takes per language; difference to our present voice with its 95 % interval.

| | right takes | likeness | melody width (half tones) | middle pitch |
|---|---|---|---|---|
| English, present | 30 of 30 | 0.794 | 5.9 | 113 Hz |
| English, dots.tts | 24 of 30 | 0.677 (-0.160 to -0.086) | 9.4 (+1.5 to +5.3) | 134 Hz |
| Spanish, base voice | 21 of 30 | 0.636 | 5.2 | 100 Hz |
| Spanish, dots.tts | 6 of 30 | 0.699 (+0.042 to +0.090) | 4.3 (-1.5 to -0.2) | 104 Hz |

- English: livelier, but it fails on right words, likeness and pitch. It is livelier by being less like the person.
- Spanish: it often swallows the first words. The comparison here is the voice without the per-person training; the tuned one we use now was not part of this table.
- Not tried: other settings, a longer sample. The 6-in-30 result could be partly our way of calling it (8-bit file, audio.cpp); the makers' own program was not tested.
- Not sent to the owner. Closed.

### P96: first real change (mall video, last line: a request to the viewer added)
| rule | result |
|---|---|
| 1. everything else the same files | yes: five voice files and the drawn faces identical byte for byte |
| 2. check finds nothing new | **no**: the new line got its own card right behind another card, 1.3 s long, a fifth picture |
| 3. at most half the time | yes: 240 s against 745 s (32 %) |
| 4. sync within 1.0 | yes: 7.66 against 7.83 |

Before that the change stopped at once: a slip in the code that the 35 dry tests could not see, because they never start the real maker. Repairs: a line that was all face stays all face; if a change fails, the video from before comes back and the person is told so. One video, one line: this shows that it works, not how often.

**Second run, after the repair (same new words, face from the first word on):** the check finds nothing new, so rule 2 holds as well. 196 s, but the voice was already there, so the time that counts stays 240 s. Sync of this second face part was not measured.
