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
