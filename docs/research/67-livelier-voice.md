# A livelier voice (2026-12-27)
The owner: "can we significantly improve the expressiveness of the audio model", then "we can go harder on the voice, cause I think it'll actually make a big difference". Standing limits: it must still sound like them, no wild emotion, English, under 6 GB, ear tests of 30 s at most. Doc 64 closed the choice of voice "without a new reason"; this request is the new reason.

**Correction found on the way:** the table made by `voice_prosody.py` had its two real recordings swapped. `a16` is the voice memo (the sample comes from it), `b16` is the sound of the video. Right values for pitch span (10 to 90 %, semitones, six windows of 7.5 s each): **memo 12.3, video 8.7 (very uneven, 4.3)**, Qwen copies 7.2 to 7.8. So the copy is flatter than the sample it learned from, but near the way the owner talks on video. "Flatter than the owner" is only half true.

## Trial 25: four ways to more melody (rules written before any take)
16 lines of the four stories (v9 to v12: all b, c, d and one opening each), 32 items per arm.
| arm | what | known? |
|---|---|---|
| q | Qwen as now, first take (seeds 1 and 5) | base |
| qp | the one of four takes (seeds 1 to 4, 5 to 8) whose pitch moves most, among those with right words, likeness 0.75 or more and middle pitch within 15 % of the median of the four | choosing by pitch movement is known (arXiv 2304.00714, only its summary seen) |
| qh | Qwen, both temperatures 1.1 instead of 0.9 (seeds 1, 5) | known setting |
| qs | the q take with its pitch curve stretched by 1.3 around its middle (Praat) | textbook |
| z0, z1, z2 | ZONOS3-Mini (Zyphra, Apache 2.0, 1.16 GB), voice fingerprint of the same 30 s sample, its "pitch_range" direction added 0, 1 and 2 times (seeds 1, 5) | the maker's own control |

**Numbers:** words right (Whisper small), likeness (CAM++), pitch span, loudness movement, words a minute, middle pitch.
**An arm goes to the ear if** words are right in at least 28 of 32, its pitch span is above q with the whole 95 % interval (bootstrap over the 16 lines, paired), its mean likeness is at most 0.05 below q, and no take used is under 0.60. qp picks on the same number it is judged by, so its span gain is expected and proves nothing; for it the ear is the only test.
**The ear decides:** one passage of about 8 s, base and at most two arms, blind order. Two questions: which is livelier, and which is still you.
**Weak points known now:** one voice, 16 lines; likeness scores have misled us before (doc 64); more pitch movement is not the same as sounding engaged.

**Trial 25, result (2026-12-27, afternoon; `results/voice_trial25.txt`, script `harness/eval/voice_lively.py`)**
| arm | words right | likeness, mean (lowest) | pitch span | minus q (95 %) | words a minute | to the ear? |
|---|---|---|---|---|---|---|
| q | 28 of 32 | 0.834 (0.74) | 5.7 | | 210 | base |
| qp, best of four | 32 (chosen that way) | 0.838 (0.78) | 7.6 | +1.9 (by design) | 208 | yes |
| qh, bolder sampling | 24 | 0.833 (0.77) | 5.3 | -0.3 (-1.1 to +0.5) | 215 | no |
| qs, stretched | 29 | 0.831 (0.77) | 7.3 | +1.6 (+1.3 to +2.0) | 210 | passes, not sent (three clips are enough) |
| z0 | 28 | 0.814 (0.70) | 9.1 | +3.4 (+2.6 to +4.3) | 150 | passes |
| **z1** | 28 | 0.811 (0.71) | 11.2 | +5.6 (+4.6 to +6.5) | 146 | yes |
| z2 | 28 | 0.790 (0.60) | 12.2 | +6.6 (+5.4 to +7.8) | 138 | passes on the edge |

- The dial does what its makers say, on a voice they never saw: +2.2 and +3.1 semitones at one and two doses, middle pitch 106, 103, 102 Hz.
- ZONOS3-Mini also talks near the owner's pace (166 words a minute in the sample), where Qwen is about 30 % too fast. Nothing was set for that.
- Small and quick: 1.16 GB of files, highest graphics memory about 1.3 GB above idle, 1 to 2 s per line (four lines, one run).
- Two of its four misses are "whole" written "hole": the same sound, so not the voice's fault. The same reader treats all arms alike, so the counts were left as they are.
- **Cost for the video:** slower speech means more seconds of face, so about 40 % more lip time for the same words, unless the script is cut.
- Not known: whether it sounds like the owner to the owner. The likeness score has let bad voices through before (doc 64).
**Ear test sent:** `livelier.mp4`, 18 s, q, qp and z1 on the first line that met the rule (v10b, seed 1), blind, key unopened. **Decision fixed now:** z1 goes on to a full video if it is called the liveliest and still the owner; if it is livelier but not them, z0 or qp is tried instead; otherwise the voice stays and qp (four takes, about 40 s more per video) is offered.
