# Social format and speed (2026-12-26, afternoon)
The owner: "I'd post this" about `hook_laptop` (the street noise makes it feel real). New order: a MoneyPrinterTurbo-style product, high quality and engaging, and as little time per video as possible. Until now the product was another chat's work; the owner moved it here today.

## 1. What MoneyPrinterTurbo does (their README and example settings, read by a helper; partly summarised)
Topic -> script -> stock clips from Pexels / Pixabay / Coverr (free keys needed) or own files -> bought or free computer voice (a clone only through VoxCPM) -> sentence subtitles, optional pop -> random music at 20 %. No graphics card needed. **Nothing found about a person on camera, lip sync or an avatar.** So its strength (cutting, subtitles, music, one click) is what we lack, and our strength is what it lacks.

## 2. What keeps people watching: thin evidence
Emplifi, brand Reels on Facebook, March 2026, sample size not stated, correlations only: speech in the first 3 s +24.7 % still watching at 10 s; a person in the first 3 s +10.1 %; text on videos that are carried by speech -6 % at 10 s; fast pacing "minimal impact"; 73 % vertical. So: face and voice at once, small clean captions, cuts that mean something, no frantic cutting. Not proof, brands are not creators.
Safe area used (guides disagree): 220 px free at the top, 420 at the bottom, 110 at the right.

## 3. The first full video (`social/v1`, 21.8 s, 1080 x 1920)
Script of five lines, face for 12.0 of 21.8 s, the rest graphics made from the owner's own material: the waveform of the real sample against the copy, real mouth against redrawn mouth with the frame number, a laptop showing the clip and the true costs. No stock, no music (added in the app, where it is licensed), effects made by our own code.
Steps in `harness/product/social/`: `voice_lines.py` (several takes, keep the middle length among those with all words right), `word_times.py` (the script's words laid onto the sound), `build.py` (cuts, zooms, sound), `overlay.html` + `overlay.mjs` (captions and graphics drawn by the installed Chrome or Edge, no install).
Checks: all words heard by Whisper on the finished sound; loudness -15 LUFS, peak -1.5 dB. Sync of the two new face lines: 7.9 / 7.1 and 7.2 / 6.3 (distance / confidence), weaker than the hook (6.7 / 8.2); both are only 3 to 4 s long.

**Times on this laptop**
| Step | Seconds |
|---|---|
| Voice, 16 takes for 4 lines (4 needed) | 231 |
| Word times | 25 |
| Lips, 12 s of face in three clips | 641 plus 12 for each start |
| Pasting the lips | about 60 |
| Cutting and sound | 30 |
| Captions, graphics, export | 25 |
| **All** | **about 17 minutes** |

## 4. P61: less time without another picture (rules before any run)
Shortcuts inside the lip model are closed: fewer guided passes and smaller crops failed on the lips (doc 57). Left is waste around it:
1. **Unpack the 8-bit file once** instead of before every layer of every call. Same numbers, about 1.1 GB more on the card. `bench_unet.py`, order A..D, D..A. Taken if the output is identical and a call is at least 5 % faster.
2. `cudnn.benchmark`; both guidance branches at once: taken only if the output differs no more than rounding and a call is at least 5 % faster on top.
3. **No waste at the borders:** length of a face clip = 16 k - 8 frames (borders can still move by 8), and no 0.4 s tail. Changes the picture slightly, so sync and border jumps are checked.
4. **Voice:** keep the model loaded between lines (its server mode) and stop at the first take with all words right.
5. Lips on the graphics card while cutting and captions run on the processor.

**Results (16:00).** `bench_unet.py`, six timed calls per setting, card started below 66 C each time:
| Setting | Seconds per call | Memory | Output |
|---|---|---|---|
| as now, 8-bit file unpacked for every layer | 1.92 | 2.6 GB | |
| 1. unpacked once | 1.87 (-3 %) | 5.0 GB | identical |
| 2. plus `cudnn.benchmark` | 1.87 | 5.0 GB | identical |
| 2. plus both guidance branches at once | 1.81 (-6 %) | 6.1 GB | differs by up to 0.026 |

- **1 and 2 fail the 5 % rule and are not used.** My guess that unpacking was a real cost was wrong.
- **Heat is the bigger loss:** the same call takes 2.6 s on average inside real runs (hook_laptop: 190 s for 74 calls), about 35 % more than on a cool card. Free cures: lift the back of the laptop, or a lower clock (needs the owner's yes and an administrator window).
- **3:** clip lengths of 16 k - 10 (the pipeline adds 2 frames) and no silent tail: 153 instead of 162 calls for the three clips of video 1 (-6 %). A block layout with fewer end blocks would give 2 more calls per clip and was dropped.
- **4:** voice model kept loaded, one take if it is right: 44 s instead of 231 s; the first takes are the same bytes as before; 2.9 GB. Starting takes 18 s of the 44.
- **5:** `make.py` runs everything from one command and pastes and aligns on the processor while the card works.

## 5. Second video, one command (`social/v2`, 17.3 s, 15:44 to 15:53)
Script: "I cloned my own voice with four different AIs. One of them turned me into a woman." The rows show the owner's own ear verdicts from trials 20 and 24 in short form. The words "a woman's voice, all of a" are pitched up in the edit (median 115 -> 175 Hz) as a joke; that effect is ours, not the sound the second model made. Face on screen 7.9 of 17.3 s.

| Step | Seconds |
|---|---|
| Voice (4 lines, 5 takes, one had a wrong word) | 46 |
| Choosing the footage | 8 |
| Lips, two clips, 204 frames, 102 calls | 478 |
| Rest of the pasting | 10 |
| Cutting and sound | 27 |
| Captions, graphics, export | 23 |
| **All** | **592** |

- Sync (distance / confidence): 6.5 / 9.2 and 6.3 / 8.2, both better than the three face clips of video 1. Two clips, footage picked by the new calmness rule and other sentences, so this does not prove the rule. All words right on the finished sound, -14.5 LUFS, peak -1.5 dB.
- **Not a like-for-like speed gain:** most of the drop from 17 to 10 minutes comes from less face on screen and the faster voice step. The lips themselves still cost about 60 s per second of face shown.
- **Heat:** 13 pauses at 87 C. 3.3 s per call here against 1.9 s on a cool card, so roughly 140 of the 334 s spent in the network were lost to heat (estimate from the bench, not a paired test). This is now the largest single loss.
- Captions now split at punctuation and cuts into even groups of at most 3 words, so no word stands alone.

## 6. Video 1 again, same words, by the one command (`social/v1b`, 22.3 s, 11.8 s of face)
The only fair speed comparison: **863 s (14 min) against about 17 min** (sum of the separate steps, not timed as one run). Voice 47 s (was 231), lips 736 s for 160 calls (was 641 plus three starts of 12 s for 162 calls), rest about 80 s. So the lips were slightly SLOWER: 20 heat pauses, 3.3 s per call. Everything won is outside the lips.

| Line | Sync before | Sync now |
|---|---|---|
| s1 (other take and other footage) | 6.7 / 8.2 | 7.0 / 8.2 |
| s2 | 7.9 / 7.1 | 7.8 / 7.3 |
| s6 | 7.2 / 6.3 | 6.2 / 8.0 |

One of three lines clearly better, two about the same: weak support for the footage rule.

## 7. Half face, half pictures (evening; the owner's direction)
"If it's a 20-second video, 10 seconds are generated, and 10 seconds are pictures that are relevant." Three changes:
- **Only the frames on screen are drawn.** Before, a line that showed the face for one second was drawn whole. In `social/v3` this is 216 frames instead of 338 (-36 %).
- **Pictures:** cut-outs of the person from their own footage (`cutout.py`, sticker and x-ray look), drawn scenes (`art` shots) and any image file (`pic` shots). `photos.py` finds public-domain photos at Wikimedia Commons and NASA without account or key.
- Two export faults found and fixed: pictures never finished loading in background browser tabs (the export hung), and 4 frames were dropped at cuts to full-screen pictures. The export now counts its frames and stops after 60 s without an answer.

### P62: all face parts as one take (rule written before the run, 19:20)
Idea: put the sound of all face parts behind each other and draw them on ONE unbroken stretch of footage. Fewer leftover frames, one start instead of four; two face shots that follow each other become seamless. Risk: the sound jumps at the joins, so lips next to a join may be wrong.
Test: `v3` again, same sound, same shots. Taken if the lip step is at least 15 % faster AND the mean sync confidence of the four parts (same treatment, padded short clips) drops by no more than 0.5 AND I see no wrong mouth at the joins. Four parts only, so weak evidence either way; different footage is unavoidable.

**Result (19:27): taken, now the default** (`"one_take": false` in the story switches it off).
| | four clips | one take |
|---|---|---|
| Lip step inside the program | 450 s | 340 s (-24 %) |
| Calls of the network | 120 | 86 |
| Heat pauses | 17 | 15 |
| Sync confidence of the finished cut, same treatment (opening / middle / last) | 6.5 / 5.9 / 3.3 | 5.7 / 6.1 / 3.3 (mean -0.2) |
Mouths next to the joins looked right on contact sheets. The middle stretch now holds two parts in one shot, so three scores instead of four; other footage; one video only: weak evidence. The last part is under one second, its score means little.
Whole video from text: voice 58 s, word times 20, footage about 8, the rest 461: **about 9 minutes for 23.3 s, face on screen 7.2 s** (sum of steps; video 1b: 14 minutes for 22.3 s with 11.8 s of face).

**A fault of mine, found on the way:** the first export of `v3` had lips 60 to 110 ms off, because cutting the sound in ffmpeg shifted it. It had already been sent to the owner; the corrected one was sent 20 minutes later. The usual sync score did not show it: it judges the face clip together with the same shifted sound. Seen only because I compared sound files before and after a rewrite. Now `lips.py` compares the timing with the original voice and stops at 10 ms. On the finished videos the offset was 0 for the faulty one, 2 to 3 for the corrected one and 2 for the older good one (same treatment). Videos v1, v1b and v2 did not use that code.

## 8. Fourth video, a true story with photos (`social/v4`, 24.3 s, waiting for the photos)
The lost Mariner 1 rocket, 1962. Face 10.8 of 24.3 s, one take of 278 frames: lip step 533 s, 128 calls, 30 heat pauses, sync 7.3 / 8.3. Everything is ready except four public-domain photos (NASA, Wikimedia Commons), whose download needs the owner's yes. New scenes: blackboard with the missing bar, a timer to 4:53, an explosion; photo shots can shake, flash and carry a label.
