# P68. A face finder we are allowed to sell

Written 2026-12-27, evening, before any of the 28 test clips was touched by the new finder.

**Why.** LatentSync finds the face with InsightFace. Those models are for non-commercial research only. The owner wants everything in the tool to be free to use commercially.
**Replacement.** Google's face mesh from the mediapipe package (Apache 2.0, about 1 to 3 MB, processor only, already installed). `harness/product/face_free.py`. LatentSync only needs three points: middle of each eyebrow and middle of the nose. The mesh points for them were picked by hand from the two published point maps, looking at 7 practice videos that are not in the test. No training, nothing fitted.
**The one change:** who finds the face. Same clips, sound, seed, passes, file, reference frames.

## Step 1, geometry: the 28 clips of P54 (6 people, 3 s), processor only
Reported, and the go for step 2: a face in every frame of all 28 clips, and frame-to-frame shake of ours at most 1.5 times InsightFace's on the mean. Otherwise the points are changed first, on the practice videos.

## Step 2, lips: the same 28 clips drawn again
Against the existing runs `p54_c7q8_*`. Limits are those of P54 (doc 59, amendment 1), on the mean of the people: opening at most 0.01 lower; closed share at most 0.03 lower; LSE-C at most 0.3 lower; finest and medium detail at most 0.05 lower; boil within 0.10. Skin colour and the border measure compare pictures at the same place; the place now differs, so they are only looked at, not judged.
**Control:** 3 of the clips drawn again with InsightFace, to see how much the program itself has moved since P54.
**Passes** if every mean is inside. **Outside in one or more:** not taken, cause looked for. Then one full-size video for the owner's eye, who has the last word.
Limits of the claim: 28 clips (under 30, weak), one seed, six known people, a clip set used before.

---
# Results (27 December, evening)

## Step 1 passed
A face in every frame of all 28 clips. Frame-to-frame shake 10.2 against InsightFace's 10.7 pixels (in the 512-pixel face picture), so slightly calmer. The face sits on average 1 pixel left and 4 pixels higher; in 95 % of frames the difference is under 12 pixels. Size 0.989. `results/p68_geometry.txt`.
**Choice made on practice videos before that:** the outermost upper eyebrow point was left out. With it the face sat 8 pixels too high and 4 % too small on 6 practice people. A seventh practice video had only half a face in the picture and no finder could use it.

## All parts of the finished-video program, commercial use (read from licences, no legal advice)
| Part | Licence | State |
|---|---|---|
| Lip network LatentSync 1.6 | code Apache 2.0, weights OpenRAIL++ | allowed, with its list of forbidden uses |
| Picture coder (Stability) | MIT | allowed |
| Face finder InsightFace | non-commercial | **being replaced here** |
| Face points for choosing footage and pasting (DWPose, S3FD) | trained on non-commercial data | **replaced**: `harness/product/social/person.py`, MediaPipe, Apache 2.0 |
| Voice Qwen3-TTS, voice changer CosyVoice 3 | Apache 2.0 | allowed |
| Spanish pack of Chatterbox | MIT | allowed |
| Word check and word times (Whisper) | MIT / Apache 2.0 | allowed |
| Cutting and writing the file (ffmpeg with x264) | GPL | allowed; a downloadable app must follow its rules |
| Caption fonts, before: Segoe UI Black and Bahnschrift (belong to Windows) | now Figtree and Barlow, SIL Open Font Licence | **replaced**, files in `harness/product/social/fonts`; five pictures compared, look nearly the same |
| Photos (Wikimedia, NASA) | per photo, stored in `sources.json` | allowed with credit where asked |
| SyncNet, DWPose, InsightFace in our tests | research | stay out of the product |

**The new face points on the owner's footage:** same piece of footage chosen (frames 64 to 438). The paste outline overlaps 92 % with the old one; the chin line sits about 1 % of the face width higher. Reading 45 seconds of footage takes 29 s, once per person, on the processor.

**First finished video with only the replaced parts** (`social/v12f`, same voice and story as `v12s`): no InsightFace, no DWPose, free fonts. Sync score 7.35 against 7.46, same offset. Five mouths and seven whole pictures looked at next to the old version by me: no new fault seen. The owner has not judged it yet.

## Step 2 passed
28 clips, 6 people, paired (`results/p68_lips.txt`, `harness/eval/p68_judge.py`): opening +0.003, closed +0.001, LSE-C -0.02, finest detail +0.010, medium detail +0.005, boil +0.039. All inside the limits. Stills of five people looked at: no difference in quality seen by me.

**Control:** 3 clips drawn again with InsightFace give the same scores as the P54 runs (detail equal to 3 places, LSE-C 7.34 against 7.31), so the program itself has not moved.

**Weak spot, noted although the rule is passed:** boil (flicker inside the mouth) rises in all five Omar clips, +0.22 on their mean, and these clips were already the worst (1.1 to 1.9 against 1.0 for real footage). The other five people stay within 0.02. Not explained. Also "stuck" rises from 0.022 to 0.067 on the mean; it had no limit.

**Default since now:** `make.py` uses the free finder and the free face points (`LS_FACE=old` brings InsightFace back, for tests only). The owner's word on the finished video is still open and can turn this round.
