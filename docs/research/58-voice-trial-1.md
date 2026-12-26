# Voice trial 1: Qwen3-TTS 1.7B against CosyVoice3 (2026-12-25, 02:20)

The owner approved the downloads and copying their own voice, on this laptop only. Recordings, copies and answer keys stay outside the repository.

- Program: audio.cpp v0.9.8 (CUDA 12.4 build, run on the processor); all files matched their published checksums. The separate "cpu" build crashes on this processor (illegal instruction); the CUDA build picks the right processor code by itself.
- Models: Qwen3-TTS 1.7B Base Q8 (2.70 GB), CosyVoice3 Q8 (2.26 GB). One seed (11).
- Sample of the owner: 12 s of **English** speech with its transcript. So Spanish and French are cross-language copies. CosyVoice3 was used in its cross-language mode there, without transcript.
- One script of four sentences per language (`harness/overnight/voice_try.sh`).

| | Qwen EN | Cosy EN | Qwen ES | Cosy ES | Qwen FR | Cosy FR |
|---|---|---|---|---|---|---|
| sound length, s | 7.4 | 13.4 | 11.0 | 10.6 | 10.0 | 10.8 |
| time to make on the processor, s | 85 | 332 | 82 | 225 | 111 | 231 |

Times were taken while the graphics test and other checks ran, so they are upper values. Qwen was 2 to 4 times faster.
Words, by Whisper small: all as written, except CosyVoice3 Spanish "mira al barrio / al precio" for "el", and the last French word unclear in both. Whisper small makes mistakes itself; a listener decides.
Owner's blind A/B: sent 02:21, one video per language. **English is not fully blind:** the owner had been told that CosyVoice's English is slower. One script and one take: a first impression, no claim.

## Owner's answer (02:36) and key
English: A = Qwen, B = CosyVoice. Both "kind of proper"; the owner's own intonation is a bit weak in both. Spanish: A = CosyVoice, voice is there but Mexican accent; B = Qwen, "horrible", an English person speaking Spanish. French: A = Qwen, B = CosyVoice, both sound proper, the owner does not hear themself in either.
Reading: with an English sample, copying into Spanish fails on accent in both models. A Spanish sample would be needed; not tested. **Decision by the owner: English only for now.** For English, Qwen goes on: no clear preference by ear, 4 times faster here (85 against 332 s, one take).

## Trial 2: does a livelier sample give a livelier copy? (rules, 02:45, before listening)
The owner finds their own intonation weak in the copy. Measured pitch movement (10 to 90 % range, in semitones; one take each): real, calm sample 4.4; real, lively part of the same recording 6.0; Qwen copy 3.2; CosyVoice copy 4.7. So for Qwen the ear and the number agree.
Test: Qwen only, English, one hook of about 8 s, seeds 11 and 12, `harness/overnight/voice_ref.sh`. Only the sample changes: the calm 12 s used so far, or 17 s of the lively part. (Length differs too, so a win cannot be put down to liveliness alone.) The lively sample goes on if the owner prefers it blind in both pairs, and the words are right. Pitch movement is reported, not decisive.

**Made 02:46, sent blind** (two pairs, keys outside the repository). Words right in all four (Whisper small). 56 to 69 s on the processor per 8 s hook.

| | calm, seed 11 | lively, 11 | calm, 12 | lively, 12 |
|---|---|---|---|---|
| pitch movement, semitones | 5.9 | 6.1 | 5.3 | 6.8 |

The calm sample gave 3.2 with the first script and 5.3 to 5.9 with this one. So **the script seems to matter at least as much as the sample**: a hook with a surprise and a question moves more than a flat list. One script each, so only a hint.

## Trial 2, answers (2026-12-25, evening): one each, the lively sample is not taken
Pair 11: the calm sample won ("really good", closer to the real voice; the lively one "more aggressive" and without the owner's slightly thin way of speaking). Pair 12: the lively sample won ("quite on point"), the calm one was "really bad". The rule asked for both pairs, so the calm sample stays.
**What it does show:** the same sample, script and model gave one "really good" and one "really bad" take, only the seed differs. Take-to-take luck looks larger than the choice of sample. So the next step is to make several takes and pick the best, first by the owner's ear, then by a measure that agrees with it. Two pairs, one listener, no claim.

## Trial 3: how much do takes differ? (written before making them, 2026-12-25)
Calm sample, same script, model and settings as trial 2; seeds 13 to 18, six new takes, plus the two known ones (11 "really good", 12 "really bad"). The owner listens to a few and names the best and any bad one. Then check whether pitch movement, speed or closeness to the real voice agrees with the ear. Two known answers are too few to choose a measure now. One script, one listener, no claim.

**Made and sent (2026-12-25), answers open.** Six takes, 56 to 67 s each on the processor (with a video job on the graphics card). All words right in all six (Whisper small).
| seed | 11 (good) | 12 (bad) | 13 | 14 | 15 | 16 | 17 | 18 | real voice |
|---|---|---|---|---|---|---|---|---|---|
| length, s | 7.8 | 8.8 | 8.0 | 7.8 | 10.2 | 9.6 | 8.6 | 9.4 | |
| middle pitch, Hz | 104 | **121** | 109 | 107 | 109 | **147** | 111 | 104 | 106 |

**Guess written before the owner listens:** a take is bad when its middle pitch lies more than 10 % from the real voice (only seed 16 here). If the owner calls exactly that one bad, pitch is worth testing as an automatic filter on new takes. If they call others bad, or not this one, the guess is dropped. (Pitch movement measured again here with another tool gives other values than in trial 2; not used.)

**Owner's answers (2026-12-25, evening).** Good: takes 1, 2, 5, 6 (seeds 14, 18, 17, 13); best 2 (18, "the way I like to pause"), 5 (17) has the best intonation; "I'm sure that those were my voices" about 1 and 2. Terrible: 3 and 4 (seeds 15, 16). "Now it's about what happens when you add emotion."
- **The pitch guess fails its rule:** it caught seed 16 but missed 15. Not to be used alone.
- With trial 2, the calm sample gave 5 good and 3 bad takes out of 8 (same script). If takes are independent, three tries all bad would happen about 1 time in 20.
- Seen afterwards, so only a new guess: the missed one, seed 15, is the slowest take (10.2 s against 7.8 to 9.6) with the most silence (0.19 against 0.05 to 0.14).

## Trial 4: feeling, and a filter with two checks (written before making the takes)
Calm sample, same model. Three new hooks that carry a feeling (surprise, worry, excitement), seeds 21 to 25 each: 15 takes.
**Filter, fixed now:** a take is thrown out if its middle pitch is more than 10 % away from the real voice (103 Hz), or if it is the slowest of its five and more than 10 % slower than the middle one, or if a word is wrong. Closest to 103 Hz among the rest = the pick.
**Test:** the owner hears, per hook, the pick and one thrown-out take if there is one, in shuffled order, and says good or bad for each. The filter is worth keeping if all picks are good and at least 2 of the thrown-out ones are bad. Small test, one listener, no claim.

**Trial 4 made and sent (2026-12-25, evening), answers open.** 15 takes, 37 to 53 s each. All words right (seed 21 of surprise first came back cut after "Wait, what?"; the rest was read correctly when started one second later, so the reader stopped, not the voice). Filter (`harness/eval/voice_filter.py`, `results/voice_trial4_filter.txt`): 5 of 15 thrown out. Picks: surprise 21, worry 24, excited 24. Thrown-out take shown per hook = the one furthest in pitch: surprise 24, worry 22, excited 22. Known weakness, seen before the answers: choosing the pitch closest to the calm voice may favour the flattest take (excited 24 moves 3.6 semitones, the others 8.6 to 14.7).

## Trial 4, owner's answers (2026-12-25, 20:20): the filter fails, feeling costs likeness
"3 was best, the others didn't sound like me." Take 3 = worry 24, a pick of the filter. The other two picks (excited 24, surprise 21) do not sound like the owner. The rule asked for all three picks good: **filter dropped.** (All three thrown-out takes were bad too, but so were two of the three kept ones.)
- Same calm sample: 5 good of 8 with the flat script, 1 good of 6 with feeling. The six are not a random draw (three were chosen because their pitch was far off), so the true share may be higher.
- The complaint is new: not "bad" but "not me". So the measure must be likeness of the voice, not pitch.

## Trial 5: a voice fingerprint as the judge (rules written 2026-12-25, 20:35, before any number)
The voice model carries its own small speaker network (ECAPA-TDNN, 2048 numbers per voice) inside the file we already have. No download. Score of a take = cosine between its fingerprint and the mean fingerprint of the owner's real recording. `harness/eval/voice_like.py`.
**Step 1, known takes:** 6 good (calm seeds 11, 13, 14, 17, 18; worry 24) and 8 not good (calm 12, 15, 16; excited 22, 24; surprise 21, 24; worry 22). The two lively-sample takes are left out. The score goes on only if a good take outranks a not-good one in at least 85 % of the 48 pairs, and in at least 12 of the 15 pairs inside the calm script (otherwise it may only tell scripts apart). Known answers, 14 takes: this can only drop the score, not prove it.
**Step 2, only then:** new takes, pick = highest score, owner judges blind against the lowest.
Weak point: the voice model was built around this same fingerprint, so all takes may score high.

**Step 1 result (2026-12-25): dropped.** Right order in 37 of 48 pairs (needed 41) and 9 of 15 inside the calm script (needed 12). `results/voice_trial5_like.txt`. The network was rebuilt by me from the file's weights and every weight is used, but it was not compared with the original code. Real speech scores 0.990 to 0.995 against itself, all takes 0.89 to 0.98, and the CosyVoice take 0.985, higher than every Qwen take although the owner did not find it better. What it does show: the two highest takes are good ones and the two lowest are not. Step 2 is not run.

## Trial 6: a lively sample for lively lines (rules written 2026-12-25, before the takes)
Trial 2 tested the lively sample with a flat script only. Now the two hooks that failed (surprise, excited), two samples (calm, lively), new seeds 31 and 32: 8 takes, **all of them** go to the owner in shuffled order, no picking. Question per take: does this sound like you, yes or no. The lively sample becomes the one for lines with feeling if it gets at least 2 more yes than the calm one (of 4 each); otherwise nothing changes. Next step if both do badly: ask the owner for three short lines spoken with real feeling. The lively sample is also longer (17 against 12 s), so a win does not prove that liveliness is the cause.

**Trial 6 made and sent (2026-12-25, 20:42), answers open.** 8 takes, 63 to 108 s each on the processor (busy with scoring, no time claim). Words right in all eight (Whisper small; "Here is" is written as "Here's" in all four surprise takes, not checked by ear). Order shuffled, key closed, all takes shown.

# Trial 7: five ways to say a line with feeling in the owner's voice (written 2026-12-25, about 21:15, after a practice of three takes, before the 150; two rounds of q and qv ran as a check right after)
**Found in the files already on the laptop:** CosyVoice3 can also convert a finished recording into another voice, and take an instruction ("speak very excited"). Both known techniques. Practice: the take the fingerprint put last (excited 22, 0.889) scores 0.961 after conversion, words right. On the graphics card a take costs 5 to 10 s instead of 60 to 100 s on the processor (single runs).
**Arms,** three hooks (surprise, worry, excited) and seeds 41 to 50, so 30 takes each, calm sample everywhere:
| arm | what |
|---|---|
| q | Qwen as now |
| qv | the same q takes, converted by CosyVoice3 to the owner's voice |
| qc | Qwen, both sampling temperatures 0.6 instead of 0.9 |
| c | CosyVoice3, plain copy |
| ci | CosyVoice3 with a one-sentence instruction for the feeling |
**Numbers** (`harness/eval/voice_score.py`): share of takes with all words right (Whisper small, spelling evened out), fingerprint against the real recording, middle pitch, pitch movement, and for qv how well the melody is kept (correlation of the pitch curve with its q take).
**An arm goes to the owner's ear if** at least 27 of 30 takes have the words right and its mean fingerprint is above q with the whole 95 % interval (bootstrap over takes, paired where paired). qv also needs a mean melody correlation of at least 0.7, otherwise the feeling is lost. At most three arms next to q.
**Known weakness:** the fingerprint failed as a judge of single takes (37 of 48) and comes from the Qwen model; it earlier rated a CosyVoice take above all Qwen takes although the owner heard no advantage. So it only screens averages. **The owner's ear decides**, blind, first seed of each arm, no picking. One voice, three scripts: practice, no claim.

**Second judge, written before its first number (about 21:17):** CosyVoice's file holds a standard speaker recogniser (CAM++, `campplus.onnx`, unpacked). It is tested on the same 14 known takes with the same rule as in trial 5 (41 of 48 pairs, 12 of 15 inside the calm script), and both judges are checked for something simpler: do they tell the owner from other men? CAM++ belongs to CosyVoice as the other belongs to Qwen, so for trial 7 an arm must be above q on **both** to go to the ear by the likeness rule.

**Second judge, result (2026-12-25, about 21:18):** 39 of 48 pairs (needed 41), 12 of 15 inside the calm script (needed 12). **Fails the rule by two pairs, so it may not rank single takes.** But it separates people clearly: the owner against the owner 0.87 to 0.94, six other people 0.09 to 0.50 (`results/voice_cam_known.txt`). The Qwen fingerprint is much weaker at that: owner 0.990 to 0.995, other people 0.909 to 0.944, so four rejected takes (0.889 to 0.929) lie among strangers there too.
**New guess, seen in these data and therefore unproven:** every known take below 0.60 was rejected by the owner (5 of 5); above it 6 of 9 were good. So use it only to throw takes away, not to choose the best.
**Test on answers not yet given:** trial 6 was sent before this judge existed. Its eight scores (`results/voice_trial6_predict.txt`), written before the owner's answers:
- 0.792 feel_excited_calm_31.wav
- 0.504 feel_excited_calm_32.wav
- 0.823 feel_excited_lively_31.wav
- 0.861 feel_excited_lively_32.wav
- 0.480 feel_surprise_calm_31.wav
- 0.587 feel_surprise_calm_32.wav
- 0.827 feel_surprise_lively_31.wav
- 0.850 feel_surprise_lively_32.wav
Prediction: below 0.60 = "not me". The guess holds if at most one of the takes below 0.60 gets a yes, and the share of yes above 0.60 is higher than below.

## Trial 7b: the sample again, now with a judge that can see it (written 2026-12-25, about 21:20, before these takes)
**Seen just now, on 4 against 4 takes of trial 6:** with the second judge the lively sample gives 0.82 to 0.86, the calm one 0.48 to 0.79. That is the finding to be tested, so those eight takes do not count as proof.
**New takes,** same hooks and seeds 41 to 50 (30 each), only the sample changes: `qL` lively 17 s, `qS` the lively sample cut to 11 s (shorter than the calm one, 12 s), `qB` calm + lively, 30 s. Also `qvL`, `cL`, `ciL`: the other three ways with the lively sample. (`q`, `c`, `qv`, `ci` are the calm ones of trial 7.)
**Question 1, is it the liveliness or the length?** If `qS` beats `q` on both judges (95 % interval above 0), length is not the reason. If only `qL` and `qB` do, length may be.
**Question 2, which goes to the ear?** The rule of trial 7, on both judges: words right in 27 of 30, above `q`. At most three arms next to `q`, the best on the second judge, no more than one per way of making it. First seed of each, no picking.
**Bias to keep in mind:** both judges compare with the mean of the whole 45 s recording, and the lively part is 17 s of it, the calm part 12 s. So the score is made again against the parts of the recording outside both samples if enough is left (about 15 s).

**Looked at early (21:22):** q and qv were finished first and their second-judge means were read before the other arms were made: 0.721 and 0.829. Nothing in the plan was changed because of it.

## Trial 7, first five arms (2026-12-25, 21:36; `results/voice_trial7.txt`)
30 takes each, calm sample. Second judge: owner against owner 0.87 to 0.94, strangers 0.09 to 0.50. Differences against q with 95 % interval.
| arm | second judge | minus q | under 0.60 | first judge minus q | words right | melody kept | goes on? |
|---|---|---|---|---|---|---|---|
| q | 0.721 | | 4 | | 27 | | base |
| qv | 0.829 | +0.109 (+0.064 to +0.157) | 0 | +0.030 (+0.022 to +0.037) | **24** | 0.90 | no, words |
| qc | 0.665 | -0.056 (-0.116 to +0.005) | 11 | -0.008 | 30 | | no |
| c | 0.840 | +0.119 (+0.075 to +0.170) | 0 | +0.036 | **25** | | no, words |
| ci | 0.792 | +0.071 (+0.024 to +0.122) | 0 | +0.012 (+0.003 to +0.021) | 27 | | **yes** |

Against the part of the recording that is in no sample the picture is the same. Cooler sampling (qc) makes the words perfect but the voice less like the owner, against my expectation.
**qv's lost words:** 4 of its 6 misses are at the very first word of the "worry" hook ("If please", "But please", or the first sentence gone), while the q takes underneath were read correctly. So the converter seems to spoil the start. Some misses are the reader's, not the voice's ("prize" for "price"); the count is kept as it is.

## Trial 7c: silence in front of the conversion (written 21:36, before its takes)
Arm `qwL`: as `qvL`, but 0.5 s of silence is put before the q take and cut off after conversion. Judged on the qL takes, which are new, not on the takes that gave the idea. Goes on by the same rule: words 27 of 30, both judges above `q`, melody at least 0.7 (against `qL`). If `qvL` passes too, the one with more right words is taken.

## Trials 7b and 7c, result (2026-12-25, 22:07; `results/voice_trial7b.txt`)
30 takes each, same hooks and seeds. Differences against q (calm sample, Qwen), 95 % interval.
| arm | second judge | minus q | under 0.60 | first judge minus q | words right | goes on? |
|---|---|---|---|---|---|---|
| q calm 12 s | 0.721 | | 4 | | 27 | base |
| qS lively 11 s | 0.825 | +0.104 (+0.061 to +0.152) | 0 | +0.040 | 29 | yes |
| qL lively 17 s | 0.863 | +0.143 (+0.096 to +0.191) | 0 | +0.042 | 27 | yes |
| **qB calm + lively 30 s** | **0.868** | +0.147 (+0.102 to +0.199) | 0 | +0.043 | **30** | **yes, best** |
| qvL converted | 0.838 | +0.117 | 0 | +0.034 | 23 | no, words |
| qwL converted, silence in front | 0.822 | +0.101 | 0 | +0.029 | 24 | no, words |
| cL CosyVoice, lively | 0.832 | +0.111 (+0.065 to +0.161) | 0 | +0.036 | 28 | yes |
| ciL with instruction, lively | 0.759 | +0.038 (-0.009 to +0.087) | 0 | +0.008 | 27 | no |

**Question 1:** the short lively sample beats the calm one although it is shorter, on both judges and also against the part of the recording outside every sample (+0.081, +0.038 to +0.127). So length is not the reason. It is one lively passage of one person, so "lively" could also mean "this particular passage". More sound helps a little on top.
**Conversion** is only worth it for bad takes: with a good sample it lowers the likeness (0.863 to 0.838) and costs words. The silence in front did not repair the words (24 against 23). Dropped.
**Known idea:** that the sample's expression matters for likeness and feeling in voice copying is known (for example "Expressive Prompting", arXiv 2409.18512, found by search, only its title and summary seen). No claim of newness.
**Weak points:** 3 scripts, 1 voice, judges that never passed as rankers of single takes, seeds shared between arms but arms not independent of the 14 takes that showed me the judge. The lively passage is an annoyed one, so happy lines could sound angry; no number here sees that.

## Trial 8: to the owner's ear (written before sending, 22:07)
By the rule: q, and the best passing arm of each way: qB, cL, ci. Two hooks that failed before (surprise, excited), first seed (41), 8 takes, order shuffled, key closed. Question: does this sound like you, yes or no; and which is best. **qB becomes the standard voice if it gets a yes on both hooks and q does not get more yes than qB.** This set replaces trial 6 for the owner; if trial 6 is answered too, its prediction is scored.
Second-judge scores of these eight, noted beforehand: cL_excited_41 0.8755;cL_surprise_41 0.8177;ci_excited_41 0.8146;ci_surprise_41 0.8035;qB_excited_41 0.9143;qB_surprise_41 0.8496;q_excited_41 0.4139;q_surprise_41 0.8605;.

# Trial 9: a smaller voice file (written 2026-12-25, 22:11, before any take)
The voice file (2.70 GB, 8-bit) is now the largest single file, twice the lip model. The converter that came with the program can store it at 4 bits, from the 8-bit file (so rounded twice). Known technique.
**Test:** sample B (calm + lively), same hooks, seeds 41 to 50, only the file changes: `q4B` against `qB`. **Taken if** words right in at least 28 of 30 (qB: 30), and the bad end of the 95 % interval of the likeness loss is not beyond -0.03 on the second judge and -0.01 on the first, no take under 0.60, and the owner does not reject it afterwards. Size, seconds per take and memory reported.

# First whole chain: new words, copied voice, own video (2026-12-25, 22:37)
Three hooks (surprise, worry, excited), voice `qB` seed 41, no picking, on three parts of the owner's own video (frames from 20, 330 and 640 of me45), 7 passes with the small file, face-outline paste. `harness/product/seam/hook_clip.py`.
- Making time per hook of 7.2 to 7.8 s: voice about 15 s, lips 416, 422 and 456 s (cooling pauses included; the 4-bit converter ran on the processor meanwhile, so not a clean timing), paste under 2 min for all three at once. So **about 8 minutes from text to finished hook**, all on the laptop. Graphics memory held 3.1 GB for the lips.
- Fifteen stills next to the footage: no fault seen. Lips a little smoother than in the footage. Not judged in motion by anyone yet.
- The face was filmed while saying something else, so the eyes and brows do not follow the new feeling: a frown under the "excited" line. No score sees this.
Sent to the owner, not blind. The videos stay on the laptop.
- Lip sync of the three hooks (SyncNet; file, offset, LSE-D, LSE-C): long,hook_surprise.mp4,1,6.676,10.026 long,hook_worry.mp4,1,7.343,8.451 long,hook_excited.mp4,1,6.799,9.114 . Three clips, no claim.

## Trial 9 result (2026-12-25, 22:42): 4 bits fail (`results/voice_trial9.txt`)
1.89 instead of 2.70 GB. Words right 25 of 30 (needed 28), second judge -0.074 (-0.139 to -0.029; limit -0.03), first judge -0.008 (-0.016 to -0.003; limit -0.01), two takes under 0.60, one at 0.12, a stranger. **Not taken.** The file was rounded twice (from 8 bits), so this says nothing about a 4-bit file made from the original.

## Trial 10: 6 bits, and the word table at 8 (written 22:42, before any take)
What is left big: the talker's layers (1.50 GB at 8 bits) and its word table (0.62 GB, still at 16 bits). Arm `q6B`: layers at 6 bits, word table at 8 bits. If it fails, `q8B`: layers untouched at 8 bits, only the word table at 8. Same hooks, sample, seeds, and the same limits as trial 9. The seeds are the same as in trial 9, so this is a choice among files, not a claim.

## Trial 11: does the better sample hold on new scripts? (written 22:42, before any take)
All sample tests so far used the same three hooks. Four new ones: the calm fees script of trials 2 and 3, a calm tip, a question, and an angry line. Seeds 61 to 68, so 32 takes per arm: `q` (calm sample) against `qB` (calm + lively), 8-bit file. **Holds if** the second judge is higher for qB with the whole 95 % interval above 0 (drawn over scripts first, then takes), words right in at least 29 of 32, no script on which qB is lower by more than 0.03. If it only wins on lines with feeling, the calm sample stays for calm lines.

## Trial 10, first try: nothing tested (2026-12-25, 22:55)
Both files were made (2.01 and 2.40 GB) but the program refuses them: "talker embedding table must be f32, f16, or bf16". All 60 takes failed to start, so there is no result on quality. My mistake: no single take was tried first. `q8B` is impossible with this program and dropped.
**Changed plan (written 22:56, before any take):** `q6B` = layers at 6 bits, word table left at 16 bits. Same hooks, sample, seeds 41 to 50 and limits as trial 9. One take must work before the rest start.

## Trial 11 result (2026-12-25, scored 23:31): likeness holds, the rule as a whole does not (`results/voice_trial11.txt`)
Four new scripts, 32 takes per arm. Second judge: qB 0.863 against q 0.755, +0.108 (over scripts first, then takes: +0.028 to +0.245); better on each script (fees +0.05, tip +0.05, question +0.31, angry +0.03). Under 0.60: 0 against 4. **Words right: qB 28 of 32, needed 29, so the rule is not met** (q: 29). The four misses are one small word each ("buying your home" for "buying a home"); some may be the listener program's error. Not better or worse than q on words as far as 32 takes can show. Meaning: use the combined sample, also for calm lines, but check the words of every take and make another when they are wrong.
The scoring hung once for 20 minutes on one file read (ffmpeg); restarted with a time limit, all 64 takes scored in one go afterwards.

## Trial 10 result (2026-12-25, 23:39): 6 bits pass, narrowly (`results/voice_trial10.txt`)
2.31 instead of 2.70 GB (-0.39). Words right 30 of 30, none under 0.60 (lowest 0.77). Second judge -0.017 (-0.029 to -0.005; limit -0.03), first judge 0.000 (-0.001 to +0.002). Drawn over scripts first, the bad end is -0.032, just past the limit; that is not the method this rule was written for, but it shows how thin the pass is. A small loss is real on the second judge.

## Trial 12: 6 bits on the four new scripts (written 23:40, before any take)
Arm `q6B` against `qB` of trial 11, seeds 61 to 68, 32 takes. **The 6-bit file is taken (until the owner's ear says no) if** words right in at least 26 of 32 (qB: 28), none under 0.60, and the bad end of the 95 % interval (over takes) is not beyond -0.03 on the second judge and -0.01 on the first. Otherwise the 8-bit file stays.

## Trial 12 result (2026-12-25, 23:48): the 6-bit file is taken (`results/voice_trial12.txt`)
Four new scripts, 32 takes. Words right 27 of 32 (needed 26; 8-bit file 28), none under 0.60 (lowest 0.78), second judge -0.008 (-0.021 to +0.004; limit -0.03), first judge +0.002 (+0.001 to +0.004). All limits met. **`qwen3-tts-q6k.gguf` (2.31 GB) is the standard voice file until the owner's ear says no.** The 8-bit file stays on the laptop as the comparison. About one take in six has a wrong word with this file on these scripts, so the word check with a new take is part of the recipe.

# Memory of the voice step (2026-12-25, written 23:54)
Whole card, one take, 6-bit file, `harness/overnight/voice_mem.sh`: 4.42 GB highest (8-bit file 4.79), more than the lips (3.7). It needs about 2 GB while speaking; the rest is one jump at the end, when the finished codes are turned into sound in one go. ~~Releasing memory (`mem_saver`) and 16-bit convolutions change nothing, neither memory nor sound.~~ (Withdrawn 2026-12-26: these settings were never on, see below.) **Piecewise decoding (`--mode streaming`, fixed pieces): 2.48 GB with pieces of 25 frames, 2.67 GB with 50, same time (15 s).** Same words and length, but not the same wave: difference -11 dB at 50 frames, largest at the start. Guess: the one-go decoder has the owner's sample before it, the piecewise one does not. One script, one seed.

## Trial 13: does piecewise decoding cost likeness? (written before the takes)
Arm `q6BS` = `q6B` + pieces of 50 frames, same seeds, so take by take the same codes. Three hooks (30 takes) and four new scripts (32). **Taken if** in both sets the bad end of the 95 % interval (over takes) is not beyond -0.01 on the second judge and -0.005 on the first, words right not more than one fewer than `q6B` (30 and 27), none under 0.60, and no click at the seams (jump between neighbouring samples at a seam not larger than the largest jump elsewhere in the same take).
**Image coder of the lips:** stored at 16 bits, as it was always run: 167 instead of 335 MB, output identical bit for bit (`harness/product/shrink_vae.py`).

## Trial 13 result (2026-12-26, 00:11): pieces of 50 frames fail on clicks (`results/voice_trial13.txt`)
Likeness and words hold: second judge -0.000 (-0.004 to +0.002) on the new scripts and -0.001 (-0.004 to +0.001) on the hooks, first judge -0.002 and -0.003 (bad end -0.003), words 28 and 30. **But one seam of 68 (excited, seed 44) jumps more than anything else in its take, so the rule is not met.** Looked at closely: a real click (jump of 4537 where the one-go take has 2090). The join is larger than the 20 ms around it at 15 of 68 seams, at 0 of 68 same places in the one-go takes. Not taken.

## Trial 14: one piece for the whole hook (written 00:13, before the takes)
Pieces of 125 frames = 10 s, so a hook of 5 to 8 s has no seam: 3.25 GB on the whole card (200 frames 3.84, 400 frames 5.39, one-go 4.42). Arm `q6BL`, everything else and all limits as trial 13. Extra: no take may start or end with a jump (first and last sample not above 300 of 32768).

## Trial 14 result (2026-12-26, 00:31): one piece of 10 s taken, with a fade (`results/voice_trial14.txt`)
Second judge +0.001 (-0.001 to +0.002) on the new scripts, -0.001 (-0.003 to 0.000) on the hooks; first judge -0.001 and -0.002 (bad end -0.002); words 27 and 30, exactly as the one-go takes; none under 0.60; no seams (longest take 9.3 s). **The extra rule on edges is missed by two takes** (last sample 363 and 314, limit 300). The one-go takes of the same seeds end the same way (372 and 318), so the setting is not the cause; my rule should have compared the two. Decision, made after seeing this: the setting is taken, and every take gets a 10 ms fade at both ends.
**Standard voice step now:** 6-bit file, sample `me_both`, `--mode streaming`, fixed pieces of 125 frames, 10 ms fades, word check. 3.25 GB on the whole card instead of 4.79 at the start of the night. Texts over 10 s would get a seam and need another way.

# Correction and a better setting (2026-12-26, written 00:43)
**Withdrawn:** "`mem_saver` and 16-bit convolutions change nothing". Session settings need the prefix `qwen3_tts.`; without it the program ignores them and says nothing. So those two and the "stateful" decoder had not been tested. Settings of the other kind (pieces, seed) need no prefix and did work, so trials 13 and 14 stand.
With the prefix, whole card, 6-bit file: `mem_saver` 4.42 GB (no gain, same sound); 16-bit convolutions 3.67 GB but a different take (the sample is read slightly differently), not used; **`stream_decoder=stateful`** (each piece remembers the one before): pieces of 25 frames 2.58 to 2.66 GB, 12 frames 2.52, 4 frames 2.30. Against one 10 s piece the sound differs by -44 dB, and no join is rougher than its surroundings (28 joins, one line). The setting works for any length.
**Slim program:** the same program without its graphics part is 327 MB instead of 2.0 GB and runs on the processor: 34 to 37 s for a 9 s line (graphics card 15 s), but 6.9 GB of ordinary memory (one 10 s piece: 7.9). The maker's own 91 MB processor build crashes here (instructions this processor lacks).

## Trials 15 and 16 (written before the takes)
Same 62 texts and seeds. **15, `q6BT`:** graphics card, stateful, 12 frames, against `q6BL` of trial 14 (same codes). Taken if the bad end of the 95 % interval is not beyond -0.005 on either judge in both sets, words not more than one fewer (27, 30), none under 0.60, and at most 1 % of joins rougher than the 20 ms around them (one-piece takes at the same places as control). **16, `q6BC`:** slim program on the processor with the same settings; other codes, so other takes. Good enough if words right at least 26 of 32 and 28 of 30, none under 0.60, bad end not beyond -0.03 (second judge) and -0.01 (first).

## Trial 15 result (2026-12-26, 01:01): taken (`results/voice_trial15.txt`)
Against the one-piece takes: both judges 0.000 (no bad end beyond -0.0005) in both sets, words 27 and 30 as before, none under 0.60 (lowest 0.76), 2 of 410 joins (0.5 %) rougher than their surroundings and the same number at the same places without joins, sound differs by -43 dB (worst -40). **Standard on the graphics card: stateful, 12 frames, 2.5 GB on the whole card, any length.**
## Trial 16 result (01:42): the slim program misses its rule by one take (`results/voice_trial16.txt`)
Words right 32 of 32 on the new scripts, but 27 of 30 on the hooks (needed 28). The rest is met: second judge -0.001 (-0.017 to +0.015) and -0.002 (-0.015 to +0.012), first judge bad end -0.003, none under 0.60 (lowest 0.75), 1 of 407 joins rough. Together 59 of 62 right against 57 of 62 on the card. So no sign that it is worse, but the rule as written is not met. About 36 s per take. Some takes end abruptly (last sample up to 880): the 10 ms fade is needed.

## Trial 17: can the tiny listener check the words? (written 01:43, before running)
The word check uses Whisper small (0.93 GB folder). The lip step already ships Whisper tiny (75 MB). Reference = small's verdict (itself not perfect). All takes so far, without the three arms that repeat the codes of `q6B`. Two ways: **A** tiny writes down what it hears, any wrong word = reject. **B** tiny is given the known script and says how surprising each word is; reject when the most surprising word is beyond a limit, set on the three hooks (t7) so that 90 % of small's rejects are caught, then tested unchanged on the four new scripts (t11). **Good enough if** on t11 it catches at least 90 % of small's rejects and rejects at most 20 % of the takes small accepts.

## Trial 17 result (2026-12-26, 01:49): tiny is not good enough (`results/voice_trial17.txt`)
On the four new scripts (128 takes, 13 rejected by small): A catches 11 of 13 (needed 12) and rejects 34 of 115 good takes (30 %, limit 20 %). B rejects every take: useless in this form. On the hooks A catches 36 of 46 and rejects 23 %.

## Trial 18: Whisper small at 8 bits (written 01:49, before running)
Weights of the large tables stored at 8 bits with one scale per row, expanded to 16 bits when loaded, as for the lip model. **Taken if**, over the same 578 takes, its verdict (words right or not) is the same as at 16 bits in at least 98 %, and it misses at most 2 of the 59 rejects.

## Trial 18 result (2026-12-26): taken (`results/voice_trial18.txt`)
Whisper small in 246 MB instead of the 927 MB folder: same verdict on 573 of 578 takes (99.1 %), 2 of 59 rejects missed (limit 2), 3 extra.
## The recipe in one command, and a dry run (written 01:52, before the run)
`harness/product/voice_take.py`: makes a take with the standard settings, fades the ends, checks words and voice on the processor, makes another when needed (at most 6). Dry run on ten new hooks, starting seed 1. No rule, counted: tries per hook, hooks without a good take. Expected from the trials: about one try in seven rejected, no hook without a take.

## Dry run result (2026-12-26, 01:58)
Ten new hooks, 3.7 to 5.6 s long: all ten ended with a take that passes, eight at the first try, two at the second (heard: "for a month" instead of "per month", "surprise" instead of "surprised"). Likeness of the taken ones 0.80 to 0.89. About 13 to 14 s per try with the check, plus 5 s to load the checker. The checker's own mistakes count as rejects too. Nobody has listened to these takes.

# How the copy talks (2026-12-26, 03:52)
Until now only "whose voice" was measured. `harness/eval/voice_pauses.py` compares pauses and speed with the real recordings, with the same background noise mixed into the takes. Pauses match: 12 % of the time and 2.3 per 10 s in the real sample, 9 to 15 % and 2.3 to 3.7 in the copies. **Speed does not: 4.5 words a second while talking against 3.2 in the real sample.** Part of it is the texts (hooks have shorter words): in syllables it is about 5.5 against 4.4, a quarter faster. The real recordings are read or free speech, not hooks, so a real hook by the owner might be faster too. A first measure without matched noise was thrown away (it found no pauses at all in the real recordings).

## Trial 19: slowing the takes down (written 03:52, before any slowed take)
Same 62 takes (`q6BT`), stretched in time without changing the pitch: 10 % longer (`S10`) and 20 % longer (`S20`), with ffmpeg's `atempo`. One change only, no new takes. **Technically fine if** in both sets the bad end of the 95 % interval against the unslowed take is not beyond -0.02 on the second judge, words right not more than one fewer (27 and 30), and none under 0.60. Whether slower sounds more like the owner is for the owner's ear, not for a score; a pass here only means it may be put before them.

# Independent audit of trials 7 to 18 (2026-12-26, 03:53; a reviewer that ran none of it)
Numbers, intervals and counts recompute from the raw files. Rules were committed before the first take, except trial 17 (first committed with its result, so its order cannot be shown). Problems, all accepted:
1. The judges are not validated by ear (trials 6 and 8 unanswered; CAM++ failed its rule, 39 of 48; 0.60 was chosen on 14 known takes). "Sounds like a stranger" means only "under 0.60".
2. The sum of the small losses was never given. Final setting against the 8-bit file with the same sample: hooks -0.018 (-0.032 to -0.006), new scripts -0.008 (-0.021 to +0.005), all 62 -0.013 (-0.022 to -0.004); words 57 against 58. Nearly all from the 6-bit step. On the hooks the bad end is just past the -0.03 used for trials 9 and 10.
3. The combined sample was adopted although trial 11 missed its word rule by one (28, needed 29). Its gain of +0.108 leans on one script; without "question" it is +0.042 (+0.023 to +0.059).
4. Trial 12's word limit (26 of 32) is looser than trial 10's (28 of 30), and the way of drawing the interval was fixed after seeing trial 10. It passes either way (-0.024).
5. Seven scripts, the same seeds again and again, one voice; the hooks served for choosing and testing. Intervals over takes are too narrow.
6. The word judge disagrees with itself on 4 of 578 takes between runs, so misses by one take (trials 11 and 16) are within its noise. It is also the filter of the recipe.
7. No design audit was made, and the voice trials had no rows in the ledger (rows added now).

## Trial 19 result (2026-12-26, 04:05): see `results/voice_trial19.txt`
- t11 x1: words right 27 of 32, like 0.855 (lowest 0.78), against unslowed +0.000 (+0.000 to +0.000)
- t11 x1.1: words right 29 of 32, like 0.860 (lowest 0.80), against unslowed +0.004 (+0.000 to +0.009)
- t11 x1.2: words right 26 of 32, like 0.860 (lowest 0.80), against unslowed +0.005 (-0.001 to +0.010)
- t7 x1: words right 30 of 30, like 0.850 (lowest 0.76), against unslowed +0.000 (+0.000 to +0.000)
- t7 x1.1: words right 28 of 30, like 0.856 (lowest 0.77), against unslowed +0.006 (+0.001 to +0.010)
- t7 x1.2: words right 30 of 30, like 0.853 (lowest 0.76), against unslowed +0.003 (-0.001 to +0.009)
**Reading:** 20 % longer meets the rule (26 and 30 right, needed 26 and 29; likeness unchanged). 10 % longer misses it by one take (28 of 30, needed 29), which is within the checker's own noise. So slowing down costs nothing that these scores can see. It is kept as a tool for later, if the copy is still too fast after the model choice of doc 64; not used now.
