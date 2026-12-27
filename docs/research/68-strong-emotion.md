# Strong emotion for the opening line, still the owner's voice (2026-12-27)
The owner on the ear test of doc 67: "b", so the present voice with the best of four takes (`qp`), not the new model. "Still not at the point we want it", "idc if the new model takes more graphics memory", "as high as possible of a sounds like u score", "we need strong emotion to drive the hook. Some users will want chill, but just in case some want strong emotion".
**Decided by that answer:** ZONOS3-Mini is out (the owner did not pick it). `qp` becomes the way every line is made. Emotion becomes a choice per line, calm by default. This replaces the "no strong emotion" wish of 2026-12-26.

## What is known (read 2026-12-27)
- **Emotion direction in the voice fingerprint** (arXiv 2606.05367, Brito and Candido, June 2026; read in full): on Qwen3-TTS 1.7B Base, exactly our model, the feeling of a copied voice sits mainly in the speaker vector and hardly in the sample's sound codes. Average "emotional minus neutral" over four actors (ESD data), times a strength, added to the target's vector. Their numbers: emotion match 0.54 to 0.93 (angry) and 0.43 to 0.69 (happy); identity 0.95 to about 0.90, about as much as real people move away from themselves when acting. The directions are published; the repository names no licence and ESD is a research set, so **fine for research here, not for a product**; for that the direction must be made from free data or by ourselves.
- **Instructions:** Qwen's CustomVoice sister model (Apache 2.0) follows "say it angrily" but only for nine built-in voices. audio.cpp can load a speaker vector beside it. A blog post says this works but drifts; nobody gives likeness numbers.
- CosyVoice3 (on disk) takes an instruction together with a sample.

## How the vector is changed without touching the program
The program computes the vector from the sample itself. Its last step is `W h + bias`, so writing `bias + strength x direction` into a private copy of the model file (2,048 numbers, 4 KB) adds the direction and leaves the sample, the sound codes and all else as they are.

## Trial 26 (rules written before any take)
The 10 opening lines of stories v9 to v12, seeds 1, 2, 3: 30 per arm.
| arm | what |
|---|---|
| q | present voice |
| an10, an25 | angry direction, strength 1.0 and 2.5 (2.5 = authors' choice) |
| ha15, ha25 | happy direction, 1.5 (authors' choice) and 2.5 |
| we, ws | CustomVoice with the owner's vector: "very excited" / "shocked, urgent" |
| ce | CosyVoice3, sample plus "very excited" |

**Numbers:** words right (Whisper small); likeness (CAM++, the owner's memo); energy ("arousal") and pleasantness from a public judge of felt emotion (audeering, wav2vec2, trained on podcasts; research licence, used only for measuring); pitch span; words a minute.
**An arm passes if** words are right in at least 26 of 30, mean likeness is at most 0.05 under q, no more than 2 takes are under 0.60, and arousal is above q with the whole 95 % interval (bootstrap over the 10 lines, paired).
**From the passing arms** the one with the most arousal goes to the ear, and a second one only if it is of another kind. For the ear each arm gives, from its takes with right words, the one with the best likeness (the owner's wish). One line, the same for all: the first in story order where every arm has a take at 0.75 or more, otherwise the first where all have right words.
**Ear:** present voice and at most two arms, blind, under 20 s. Which would make you stop scrolling, and which are still you. The ear decides.
**Weak points known now:** one voice; the arousal judge reads mostly loudness and pitch; likeness scores drop for a real person who acts, so 0.05 is a guess; they have also been wrong before.

**Trial 26, result (`results/voice_trial26.txt`)**
| arm | words right of 30 | likeness | under 0.60 | energy, minus q (95 %) | pitch span | words a minute |
|---|---|---|---|---|---|---|
| q | 24 | 0.799 | 0 | (0.398) | 6.8 | 205 |
| an10 / an25 | 24 / 23 | 0.811 / 0.807 | 0 | -0.01 / -0.02 (-0.04 to 0.00) | 6.9 / 7.0 | 205 / 208 |
| ha15 / ha25 | 25 / 24 | 0.814 / 0.813 | 0 | -0.01 / 0.00 | 7.3 / 7.2 | 206 / 204 |
| we, excited | 27 | **0.533** | 21 | **+0.19 (+0.14 to +0.24)** | 10.2 | 161 |
| ws, shocked | 29 | 0.497 | 27 | +0.13 (+0.09 to +0.17) | 8.6 | 172 |
| ce, CosyVoice "excitement" | 24 | 0.803 | 0 | +0.07 (+0.05 to +0.10) | 7.8 | 198 |

- **No arm passes.** The word limit (26) was set above what the present voice itself reaches (24): the reader hears "fill" as "feel" and "a whole" as "the whole" on two lines in nearly every arm. A badly set rule; from now on: at most two right lines fewer than q.
- **The published emotion directions do nothing here.** The patch does reach the sound (the files differ), but energy, pleasantness and pitch stay put. One difference from the paper is our 30 s sample; whether that is the cause is tested below.
- **CustomVoice acts for real but is somebody else** (0.53): a vector it was not trained on is not enough.

## Trial 27 (rules written before any take): keep the acting, bring back the voice
Same lines, seeds, numbers and ear rule as trial 26, with words at most two fewer right than q.
| arm | what |
|---|---|
| vc | the `we` takes, re-voiced with the owner's sample by CosyVoice3 (sound to sound, no text) |
| xo, xoha25, xoan25 | present model with the speaker vector only (no sample codes): plain, happy 2.5, angry 2.5. Tests whether the long sample drowns the direction |
| ch, ca, cl | CosyVoice3 with the exact sentences it was trained on: very happy, very angry, as loud as possible |

**Trial 27, result (`results/voice_trial27.txt`)**
| arm | words right | likeness (lowest) | under 0.60 | energy, minus q (95 %) | middle pitch | words a minute | passes |
|---|---|---|---|---|---|---|---|
| q | 24 | 0.799 (0.67) | 0 | (0.398) | 116 Hz | 205 | |
| vc, acted then re-voiced | 22 | 0.767 (0.61) | 0 | +0.10 (+0.08 to +0.13) | 126 | 161 | yes |
| xo, vector only | 29 | 0.760 (0.56) | 1 | 0.00 (-0.02 to +0.02) | 106 | 173 | no |
| xoha25 | 29 | 0.471 | 30 | +0.30 (+0.27 to +0.33) | **233** | 162 | no |
| xoan25 | 30 | 0.615 | 13 | +0.28 (+0.26 to +0.30) | 171 | 163 | no |
| ce (trial 26) | 24 | 0.803 (0.71) | 0 | +0.07 (+0.05 to +0.10) | 121 | 198 | yes (new word rule) |
| **ch, "very happy"** | 29 | 0.765 (0.66) | 0 | **+0.20 (+0.18 to +0.22)** | 137 | 161 | **yes** |
| ca, "very angry" | 26 | 0.722 (0.58) | 1 | +0.28 (+0.27 to +0.30) | 151 | 173 | no (0.077 under q) |
| cl, "as loud as possible" | 28 | 0.718 (0.61) | 0 | +0.31 (+0.28 to +0.34) | 182 | 144 | no |

- **The long sample is what drowns the direction.** Same model, same vector change: no effect with the 30 s sample, a very large one without it. At 2.5 it overshoots on this voice (pitch doubled).
- **CosyVoice obeys the exact sentences from its own training list far better than our wording** ("Speak with a lot of excitement": +0.07; its own "very happy" sentence: +0.20). It is on disk already (2.3 GB, Apache 2.0).
- **How high can the likeness score go?** The owner's real video, cut in 3.5 s pieces, scores 0.785 (lowest 0.70) against the memo by the same judge; the memo against itself 0.855. So 0.80 is already at the level of the real person and a higher number means nothing; between 0.76 and 0.80 only the ear can tell.

## Trial 28 (rules written before any take): a smaller dose on the present model
Rules as in trial 27. xoan10, xoha10: vector only, strength 1.0. s5an25, s5ha15: a 5 s sample instead of 30 s, with the authors' strengths. **To the ear:** the present voice, `ch`, and the most energetic passing arm of this trial; if none passes, `vc`.

**Trial 28, result (`results/voice_trial28.txt`)**
| arm | words right | likeness (lowest) | under 0.60 | energy, minus q (95 %) | words a minute | passes |
|---|---|---|---|---|---|---|
| **s5an25**, 5 s sample, angry 2.5 | 25 | 0.777 (0.61) | 0 | **+0.13 (+0.10 to +0.16)** | 185 | **yes** |
| s5ha15, 5 s sample, happy 1.5 | 25 | 0.796 (0.60) | 1 | +0.02 (-0.01 to +0.06) | 188 | no |
| xoan10, vector only, angry 1.0 | 29 | 0.718 (0.60) | 0 | +0.12 (+0.09 to +0.14) | 173 | no |
| xoha10, vector only, happy 1.0 | 30 | 0.670 (0.52) | 3 | +0.12 (+0.09 to +0.14) | 176 | no |

- The sample's length sets how much of the direction gets through: none at 30 s, +0.13 at 5 s, +0.28 with no sample (angry 2.5). The three samples are different recordings, so length is the likely reason, not a proven one.
- **Sent to the ear:** `emotion.mp4`, 12 s, line v9a2, arms q, ch and s5an25, blind, key unopened. In this clip q is the take most like the owner, not the liveliest of four.
- **Decision fixed now:** an arm becomes the "strong emotion" choice for opening lines if the owner says it would stop them scrolling and it is still them. If both do, the livelier by their words. If neither is them, the next step is an emotional sample recorded by the owner, not more settings.
- **Before a product:** `ch` is free to use (Apache 2.0). `s5an25` uses a direction made from a research data set, so it would have to be made again from free recordings.

**In the video maker now:** every line is made four times and the one whose pitch moves most is kept, among takes with right words, likeness of 0.75 or more and a middle pitch within 15 % of the others (`voice_lines.py`; same measure as in the blind test). Two lines tried: pitch span 7.0 against 4.7 for the first take, and 6.4 against 3.7. The step took 65 s for those two lines, start included.
