# Voice, done properly: what we know, what we do not, and a fair test (2026-12-26, 03:59)
The owner is not satisfied with the voice and asked for deep research, assessment and experiments. This replaces the string of small trials in doc 58 as the plan.

## 1. Assessment: what doc 58 did not do
- **Two models compared, on one or two takes each.** The first choice of our own model search (VoxCPM2, `lit/J1_voice_cloning_2026-12.md`) was never run.
- **Every choice after trial 7 rests on speaker recognisers that failed their own check against the owner's ear** (37 and 39 of 48 pairs, needed 41).
- **No comparison with the truth.** The owner never said the hooks, so nobody can say how they would have sounded.
- The owner's ear has answered on 14 takes in all. Trials 6 and 8 are open.
- Measured last night: pauses as in the real recordings, but the copy talks about a quarter faster (doc 58, "How the copy talks").

## 2. What the literature says (read 2026-12-26)
- **Copies smooth the accent away.** 86 non-native English speakers copied with ElevenLabs V3, XTTS and Chatterbox; 177 US raters, 4,000 pairs: the copies were judged significantly more "native", while the ECAPA likeness stayed high (arXiv 2605.16578) [page read by a helper]. Qwen was not in that test.
- **Likeness scores hardly follow listeners.** 47 listeners, 200 pairs with the same words, Scottish and Australian voices: ECAPA against rated speaker likeness -0.11, against rated accent likeness -0.32; the best of seven measures reaches 0.46 on one of three ratings and is weak on the others. Rated accent and rated speaker likeness go together (0.71) (arXiv 2610.37912, table 2) [verified, PDF read].
- **Longer samples copy the way of speaking better, up to about 10 minutes** (arXiv 2610.19774, Qwen-based, their own trained version; the length curve is shown for Chinese only) [page read by a helper]. We have 90 seconds of the owner.
- **ElevenLabs asks 1 to 2 minutes for its quick copy and at least 30 minutes for its professional one,** and says the quick one may struggle with uncommon accents [search summary, not opened].
- **Training on a few minutes** is not expected to beat a plain copy [search summary]; the owner declined training anyway.
- **One hands-on test of 11 open models** (one take per line, English and Chinese, a speaker score, so weak by the point above): VoxCPM2 0.78, IndexTTS-2.5 0.78, CosyVoice3 0.77, Chatterbox 0.75, Qwen3 0.74; wrong words 1.8, 5.4, 9.7, 8.7, 1.4 % (terryl.in, 2026-12-10) [page read by a helper].
- **IndexTTS-2.5 takes the feeling from a second recording and has a length control** (`emotion_alpha`, `duration_scale`), both of which are our open problems (audio.cpp docs) [page read by a helper].

**Guess that follows, not shown:** part of "good, but not me" is the owner's own accent and rhythm being smoothed, which our scores cannot see.

## 3. The fair test: the same words, real and copied (trial 20)
**Question.** Which system comes closest to the owner when they say the very same words?
- **Truth:** lines the owner really said, none of them inside a sample. Two come from the voice memo (sample: `me_both`, 30 s of the same memo), four from the sound of the video (sample: another 16 s of the same video), so microphone and mood match. Texts and sound stay outside the repository.
- **Systems, same sample, same lines, first take with all words right, no other picking:** Qwen3-TTS (6 bits, now standard), CosyVoice3, and, if the owner allows the downloads, VoxCPM2 and IndexTTS-2.5.
- **Judge:** the owner, blind, order shuffled per line, the real recording hidden among them. Per clip a mark from 1 (not me) to 5 (that is me). A second listener who knows the owner well is worth more than any score, because people hear their own voice differently from others.
- **Reading, fixed now:** the test counts only if the hidden real recording gets the highest mean mark. A system replaces Qwen if its mean mark is at least 0.5 higher over at least 6 lines and it is higher on at least 4 of them. Otherwise Qwen stays and the sample is the next thing to change.
- **Numbers reported beside it, deciding nothing:** speed, pauses, pitch movement and wrong words against the real line.
- Weak points: one voice, one or two listeners, few lines. A choice for this project, no general claim.

## 4. After that, one at a time
1. More sound of the owner: 15 s, 45 s, 90 s and, with a new recording, several minutes.
2. Feeling: the owner reads three real hooks (happy, surprised, worried); the same words copied, compared as in trial 20.
3. Speed: only if the copy is still too fast with the winner.

## Trial 20, first two systems made (2026-12-26, 04:09), not yet heard
Six lines (two from the voice memo with the 30 s sample, four from the video's sound with a 16 s sample of it), first take with all words right. `harness/eval/voice_same.py`, numbers in `results/voice_trial20_numbers.txt`. **Qwen is faster than the owner on all six lines, 21 % on average** (5 to 47 %). CosyVoice is right on average (0.99) but swings from 0.71 to 1.56. **Pitch and melody are not usable:** the tracker finds almost no movement in two real lines (0.2 and 2.1 semitones), which cannot be right. The ear test waits for the owner's answer about the two downloads, so that they listen once, not twice.

## Trial 21: does a longer sample bring the owner's own speed? (written 04:09, before the takes)
Same six lines, Qwen, seeds 1 to 3, all takes counted. `short` = the samples of trial 20 (30 or 16 s), `long` = both together (46 s; no test line is in it). One number: how many times faster than the real recording. **Works if** the mean over lines is at least 0.07 closer to 1 and at least 5 of 6 lines are closer to 1. Weak point: two rooms in one sample.

**Withdrawn before anyone listened (2026-12-26):** the first takes used a sample and real lines cut from a 16 kHz copy, which dulls both. Everything was cut again from the original files at 24 kHz and all takes are made again. While doing this I found that my notes had the two recordings swapped (the 30 s sample is from the voice memo, not the video); corrected above. The numbers in `results/voice_trial20_numbers.txt` are replaced when the new takes are done.

## Trials 20 and 21, numbers on the new takes (04:24)
- Trial 20: Qwen x1.22 faster than the owner on the same words, faster on all six lines; CosyVoice x1.01 on average, from 0.79 to 1.56 (one take per line).
- **Trial 21: the longer sample fails, and in the wrong direction.** Three seeds per line: short samples x1.25, 46 s sample x1.41; long is further from the owner's speed on 6 of 6 lines. The 46 s sample is spliced from two rooms, so the length is not proven to be the cause.
- **A likely reason, from a user report** (Qwen3-TTS issue 239, no word from the makers) [page read by a helper]: when a sample with its transcript is given, the text runs ahead of the speech and the model drifts to its own pace, about 195 words a minute for five samples of 112 to 182. 12.9 s sample +16.7 % drift within one text, 4 s sample -2.3 %. The setting that avoids it in the original program (`non_streaming_mode`) is not offered by ours for this way of copying. So the change from a 12 s to a 30 s sample in doc 58 (trial 7b), made on a likeness score, may have cost the owner's pace.

## Trial 22: a sample of 5 s, or the voice without its transcript (written 04:24, before the takes)
Same lines, seeds and measure as trial 21, against `short` (30 or 16 s). Arms: `s5` = about 5 s of calm speech from the same recording as the line; `xp` and `xi` = the `short` samples but only the voice print, no transcript (`x_vector_only_mode`, text given at once or bit by bit). **An arm works if** its mean over lines is within 0.10 of the owner's speed and at least 5 of 6 lines are closer than `short`. Words right are counted and must not be more than one fewer than `short`. Likeness is for the ear: a 5 s sample may well sound less like the owner.

## Trial 22 result (04:33): no Qwen setting brings the owner's pace (`results/voice_trial22.txt`)
| sample | times faster than the owner | closer than now | words right |
|---|---|---|---|
| now (30 or 16 s) | 1.25 | | 16 of 18 |
| 46 s, two rooms | 1.41 | 0 of 6 | 16 of 18 |
| 5 s | 1.22 | 3 of 6 | 16 of 18 |
| voice print only, no transcript | 1.10 | 4 of 6 | 18 of 18 |

- **5 s fails.** So my explanation "the sample is too long" is not supported between 5 and 30 s: the pace hardly changes. Only the 46 s sample is worse, and it is also the only one from two rooms.
- **Voice print only misses the rule** (4 of 6 lines closer, needed 5). Its mean of 1.10 hides lines from 0.84 to 1.51. It also gives up the owner's way of speaking by design. `xi` is the same file bit for bit as `xp`: that setting did nothing, so it was not tested.
- **Left for pace:** stretch the finished take (trial 19: costs nothing the scores can see), or a model with a length control.
- Six lines, one voice, free speech with hesitations: the owner may well say a written hook faster than these.

**Ear test, fixed before anyone listens:** if the two downloads are allowed, the arms are Qwen, CosyVoice, VoxCPM2, IndexTTS-2.5 and the hidden real recording. If not: Qwen, the same Qwen takes slowed by 20 %, CosyVoice and the real recording (made and waiting, 24 clips, 2.5 minutes). The rule of section 3 stays.

## Trial 20, all four systems made (2026-12-26, 12:46), sent to the owner, not yet answered
The owner allowed the two downloads (checksums right). Six lines, first take with all words right; VoxCPM2 needed a second seed on one line, IndexTTS-2.5 on none. `results/voice_trial20_numbers.txt`.
| system | times faster than the owner, mean (range) | highest graphics memory | seconds per take, checking included |
|---|---|---|---|
| Qwen, 6 bits | 1.22 (1.06 to 1.47) | 2.5 GB (doc 58) | 13 to 15 |
| CosyVoice3 | 1.01 (0.79 to 1.56) | not measured here | |
| VoxCPM2 | 1.16 (0.88 to 1.37) | 4.7 GB | 9 to 13 |
| IndexTTS-2.5 | 0.81 (0.62 to 0.96), slower on all six | 5.9 GB | 16 to 19 |

- IndexTTS has a length control, so its slowness can be set; it is also close to the 6 GB limit and would need shrinking. Neither matters unless the ear prefers it.
- VoxCPM2 may retry a bad take by itself inside one seed (its default); that was left on.
- Video `voice_test.mp4`: 30 clips, seed 41, key unopened. The rule of section 3 decides.

## Trial 20, the owner's answer: one line only (2026-12-26)
They listened to line 1 of 6 and stopped: 3 minutes is too long. Words, not marks: Qwen "great", CosyVoice "great", VoxCPM2 "good", IndexTTS-2.5 "not even me", the hidden real recording "is me". **One line, so the rule of section 3 is not met and nothing is decided by it.** What it does show: on this line the owner told the real recording from all four copies. The key was opened for line 1 only.
- **Dropped after this answer (a choice made on one line, not a result):** IndexTTS-2.5 and VoxCPM2. Neither beat Qwen and both need about twice its graphics memory.
- **Short follow-up, trial 23, fixed before it is heard:** Qwen against CosyVoice, the same takes, the three shortest lines (v2, m5, m2), blind pairs, half a minute, "which one is more you". CosyVoice replaces Qwen only if it is picked on 3 of 3; otherwise Qwen stays. Three pairs is weak (3 of 3 happens by luck 1 time in 8 for a given voice).
- For all later ear tests: half a minute at most.

**More from the owner on line 1 (2026-12-26, afternoon):** Qwen and CosyVoice: "that's me". IndexTTS sounded affected and slipped into a woman's voice for a moment, as if somebody else were talking: a glaring fault that the word check and the likeness score (0.79 on that take) both let through. VoxCPM2: okay, not memorable. **Direction:** no strong emotion wanted, because the video cannot follow a face that moves a lot; what is wanted is natural speech in a few variations. Section 4, point 2 (happy, surprised, worried) is dropped.

## Trial 24: do we get useful variations of one hook? (written before the takes; exploratory, no pass rule)
Two hooks, four seeds each, three ways: the standard sample, only its lively part, CosyVoice. Reported: length, pitch, pitch movement, words right. Then one clip of under half a minute for the owner: the same hook three times, one from each way, each the first seed with all words right. Questions: are all three you, and do they differ enough to be worth choosing from?

**Trial 24, takes made (`results/voice_trial24.txt`).** All words right: standard sample 6 of 8, lively part only 8 of 8, CosyVoice 7 of 8 (8 takes each is too few to rank them). The same hook runs from 4.4 to 6.4 s and from 2.5 to 4.1 s, so takes differ in pace by a third or more, from the seed alone too (4.95 to 6.13 s in the standard way). Whether that is heard as useful variation is for the owner: `hook_three_ways.mp4`, hook 1, seed 1 of each way, blind order. It replaces trial 23, which stays unanswered (no choice between the two voices is needed if both are used for variation).

**Trial 24, the owner's answer (2026-12-26, afternoon):** A > C > B; "only A really sounded like me", B and C "at times, but then it'd feel off", would only pick A. Key: A = Qwen with the standard 30 s sample (the present default), C = CosyVoice, B = Qwen with only the lively part.
- **Decision: the present voice stays** (Qwen, 6 bits, `me_both`). CosyVoice and the lively-only sample are not used for variations. Variations come from the seed only, and that is not yet heard.
- **The scores would not have shown it:** likeness 0.885, 0.855, 0.854, and the lively-only sample had the most right words (8 of 8).
- Weak: one hook, one take of each, one listener who made the samples. Good enough to choose for this project, no general claim.
- The same take is now being put on the owner's video (`hook_laptop`).

**First hook with the chosen voice (13:59):** `hook_laptop`, 6.1 s, lips 308 s and paste 22 s, plus about 16 s for the voice. Sync distance 6.714, confidence 8.154, offset 1; the three earlier hooks had 6.7 to 7.3 and 8.5 to 10.0. Sent to the owner, no answer yet.
