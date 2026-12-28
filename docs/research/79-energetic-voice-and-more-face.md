# A voice for people who scroll, and more moments of face (28 December 2026)

**The owner, after the house video with less face (`v12h`):** the voice is far too slow and tame for social media, "something more exciting". Less face: would not post; wants "a little bit more face, or more cuts where my face suddenly shows up"; liked the moment it cut back to the face. For estate agents the face is the business, so viewers must remember it. 4 passes instead of 7: "looked fine".

**A mistake of mine behind the slow voice:** `v12f`, `v12f4` and `v12h` use the lines of `v12s`, which I had stretched to 87 % speed in an earlier test (doc 66). The untouched lines run at 213 to 225 words a minute. Whether slower was better was left "for the owner's ear"; the answer is no.

## Trial 31, written before any take: an excited sample
Doc 72 showed that the model copies the mood of its sample. So: `me_hype`, made from excited sentences in the owner's voice by two free models (`p74_hype.py`), none of them in a test.
| arm | what |
|---|---|
| q | present voice, 30 takes of trial 26 |
| ch | CosyVoice3 "very happy", 30 takes of trial 27 |
| **hy** | present model with the excited sample |

Same 10 opening lines, 3 random starts, same table as doc 68. **hy passes if** words are right in at most two takes fewer than q, mean likeness is at most 0.05 under q, at most 2 takes are under 0.60, and the energy score is above q with the whole 95 % interval. **If it passes,** it speaks the next finished video, brought to 210 words a minute if it is slower. If only `ch` passes, `ch` speaks it. The owner's ear decides, in a real video.
**Weak:** the likeness score has been wrong before; the sample is a copy of a copy.

## More moments of face at the same cost
Drawing time depends on the seconds of face, not on the number of cuts. New edit rule to try: about 11 to 12 s of face in 26 s, cut into 6 or 7 short appearances, never longer than 6 s without the face.

**Trial 31, result (`results/voice_trial31.txt`)**
| arm | words right of 30 | likeness (lowest) | energy, minus q (95 %) | melody | words a minute | passes |
|---|---|---|---|---|---|---|
| q | 24 | 0.799 (0.67) | (0.398) | 6.8 | 205 | |
| ch | 29 | 0.765 (0.66) | +0.20 (+0.18 to +0.22) | 9.2 | 161 | yes (trial 27) |
| hy | 25 | 0.734 (0.56) | +0.06 (+0.04 to +0.08) | 8.5 | 224 | **no**, likeness 0.065 under q (limit 0.05) |

The sample does carry its mood over, but choosing it by melody took four Chatterbox clips: lively up and down, yet low and not loud (middle pitch 118 Hz against about 150 for the CosyVoice clips). Melody is not energy.

## Trial 32, written before any take: the same with CosyVoice clips only
`hc`: present model, sample `me_happy` from four of the CosyVoice "very happy" clips already made (sentences 3, 9, 5, 2: the most melody among those with likeness 0.75 and at least 160 words a minute, by the rounded numbers in the log; for sentence 5 the faster of its two clips). Same lines, starts, table and rules. **If it passes it speaks the next video; if not, `ch` does, sped up by at most 1.2.**

**Trial 32, result (`results/voice_trial32.txt`):** `hc` has the most energy of all (+0.23, +0.20 to +0.25), 29 of 30 lines right, 197 words a minute, but likeness is 0.694 (0.105 under q): **fails**. Pattern over both rounds: a copy of a copy loses the person, the more so the stronger the mood. So `ch` speaks the next video, sped up by at most 1.2 to about 193 words a minute (`"mood": "happy"` in `voice_lines.py`).

**The owner's answer on `v14` (28 December):** would not post it because of the voice: it has emotion now but does not feel natural, it sounds soft and unlike them. The rest was good.

**Why (measured afterwards, `voice_prosody.py`):**
| | middle pitch | pitch span | pauses |
|---|---|---|---|
| four real recordings | 109 to 115 Hz | 12.1 to 13.2 semitones | 0 to 2 % |
| `v14`, "very happy" voice | 143 to 181 Hz | 7.9 to 12.5 | 4 to 14 % |
| `v12`, present voice at its own speed | 106 to 119 Hz | 4.5 to 12.3, mostly about 5 | 0 to 10 % |

The excited voice is about 5 to 9 semitones too high and chopped; the calm one has the right height but is flat. The likeness score saw neither. My picker compared a take's pitch with the other takes, so a voice that is always too high passed. **The energy score rewarded exactly what the owner disliked.** It is no longer a goal.

## Trial 33, written before any take: natural first
**Target:** the owner's own way of speaking: middle pitch 100 to 125 Hz, span as near to 12.5 as possible, pauses under 6 %, at least 190 words a minute, all words right, likeness at least 0.75.
**Text:** the same story as people say it: contractions, short clauses, no exclamation marks.
**Arms:** present model with `me_both` (`nb`) and with `me_lively` (`nl`), 5 lines, 6 takes each, at their own speed. Per line the take nearest to the target is kept.
**Goes to the owner's ear if** at least 4 of 5 kept takes are inside all limits and the mean span is at least 8. The arm with the larger mean span is sent, one short sound. Weak: one person, one story; the ear decides.

**Trial 33, result:** 5 of 5 kept takes inside all limits for both arms (pitch 101 to 118 Hz, pauses 0 to 6 %, likeness 0.81 to 0.89), mean span 7.4 (`nb`) and 7.7 (`nl`) against the limit of 8: **missed, narrowly**. Afterwards: the limit came from long recordings. In pieces of 5 s the owner's real speech spans 7.2, 10.4 and 12.7 semitones in three recordings (middle half 4 to 12), so the kept lines lie inside their range, towards its flat end. It goes to the owner's ear anyway, in a finished video (`v15`, sample `me_lively`), because the rejected voice was the alternative.
**Now in `voice_lines.py`:** a take's pitch is compared with the person's own sample, not with the other takes; takes above 240 words a minute are left out when slower ones are right.
