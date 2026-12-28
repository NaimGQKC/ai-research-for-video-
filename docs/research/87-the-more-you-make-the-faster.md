# 87. The more videos a person makes, the faster the next one (28 December 2026)

Written before the numbers. Owner's idea: "maybe there are certain frames that are just copyable", so the work of earlier videos should make the next one cheaper. Owner's verdict on `v18es` (Spanish, own Spanish sample): good enough, feels like their voice, would post it; 5 + 12 minutes is too long.

## Where the 17 minutes of `v18es` went
| Part | Seconds |
|---|---|
| Voice, 6 takes wanted per line | 284 |
| Lip step | 613 |
| of it network | 398 (117 calls, 3.4 s each; 1.9 s on a cool card, doc 82) |
| of it turning drawings into pictures | 102 |
| of it finding the face and encoding the footage | 51 |
| Pasting, graphics, sound, export | about 100 |

**Fault found:** the store of doc 78 was not used at all (`store used {}`): the chooser of footage took a calm stretch that no earlier video had used.

## A. Prefer footage that is already stored
`lips.py` takes a stored stretch when it is about as calm as the calmest one (at most 15 % more restless). Pass: the next plan for `v18es` finds everything in the store; the old videos keep a stretch as calm as before within that limit.
Real time: `v18p3` = `v18es` again, same voice, footage and cuts, store full, **3 passes instead of 4**. Two changes at once, so it says what the package costs, not what each part gives. Score on the face-only clip, LSE-C at most 0.30 lower than `v18es`, same offset. Then the owner's eye.

## B. Trial 37: the voice checker on the graphics card
Now the three checks (words, likeness, accent) run on the processor and take longer than the speaking. Words and accent go to the graphics card at 16 bits.
**Pass, on at least 200 old takes:** right/wrong verdict the same in at least 99 %, accent share within 0.05 in at least 98 %, memory of the voice step under 6 GB, at least 3 times faster. Then `v18es`'s lines once more with 3 takes instead of 6, timed.

## C. P83: the first pass from memory
In the first pass (step 999) the picture is pure noise, always the same noise, and the footage is the same. So the network's answer depends only on the footage frame (stored already, without sound) and on the sound. The *difference the sound makes* might be looked up from earlier videos: frames with nearly the same sound.
**Step 1, without making a video:** first-pass differences (with minus without sound) of several earlier sound tracks of the same person; for each frame of a held-out track the difference is guessed as the mean of the nearest frames in sound from the other tracks. Pass: the guess explains at least 70 % of the variance in the mouth area (R2), against the control "mean difference, no look-up".
**Step 2 only if passed:** clips with the guessed first pass against the real one and against simply leaving a pass out at the same cost (rule of doc 75).

## D. P85: the last step, drawings into pictures (written before the numbers)
In `v18p3` it took 98.6 of 318.6 s, 216 ms a picture. Today it decodes the whole 512 x 512 face, one at a time, and then only the part around mouth and cheeks is pasted. Ways: two or four at a time; only the rows and columns that are pasted plus a margin; another memory layout.
**Goes on to a finished clip if:** at least 15 % faster per picture; in the pasted area mean difference under 1 of 255, worst picture under 2, colour shift under 0.5; the lip program stays under 4 GB. 32 real drawings of the owner. A cut-out changes the averages inside the decoder, so a colour shift is what I expect to fail (as in P51).
**First numbers (32 drawings):** two or four at a time and the other memory layout give the same pictures and no gain. Decoding only rows 16-64 and columns 4-60 is faster but shifts the skin colour (mean 2.06, worst picture 3.31, shift up to 0.92): **fails**, as expected.
**Second try, written before its numbers (P85b):** the shift comes from the decoder's layers that divide by the average and spread over the whole picture. For one person in one clip these hardly change, so they are measured once on 8 full faces spread over the clip and then kept fixed while only the cut-out is decoded. Same limits. Timed in turns with today's way, so that heat hits both alike. Judged on 32 drawings that are not among the 8.

**P85b, result on drawings (32, not the 8 learnt from):** rows 16-64 with fixed averages: 92 against 130 ms (29 % less), mean 0.41, worst picture 1.24, colour shift at most 0.03: **passes**. Cutting columns as well fails (the redrawn area reaches column 18 of 512). Fixed averages alone, without a cut: 0.40, so the cut itself adds nothing. Next: the whole lip step of `v18p3` again with the same start, compared picture by picture.

## E. P86: the forehead cut of P51 once more, with fixed averages (written before any clip)
P51 left out the forehead (rows 0 to 15 of 64) in the lip network: 27 % less work per pass. Sync, opening and detail were fine, but the chin got up to 13 of 255 darker and the lips closed half as often. It was closed. **New reason to open it:** P85b shows that exactly this kind of colour shift comes from averages over the whole picture and goes away when they are kept fixed.
**How:** in every pass one or two of the 16-frame blocks are run whole; the averages of each normalising layer are kept, separately per pass and for the runs with and without sound; the other blocks are run without the forehead and use them.
**Runs:** the four practice clips, 4 passes, same seed, sound and examples as the base `p70_b4_*`. Arm `cf` only. Known for comparison: `all` of P51.
**Pass (limits of P51 and P54, against the base on the mean of the clips):** opening at most 0.01 lower, closed share at most 0.03 lower, LSE-C at most 0.3 lower, finest and medium detail at most 0.05 lower, boil within 0.10, mean skin colour inside the redrawn area within 1.0 of 255 per clip and channel, no edge under the chin in the stills. Then the 28 clips; not better than "one pass fewer" (3 passes save 25 %) is not enough reason to stop, because both can be used together.

# Results (28 December 2026)
**A, store.** On four old stories the chooser now takes a stored stretch (`v15` 64-438, `v16` 64-422, `v17` 0-406, `v18es` 672-1126), all inside the 15 % limit. `v18es` again with a full store and 3 passes (`v18p3`): lip step 356 s against 613 s, everything after the voice 442 s against 700 s; network 194 s (88 runs) against 398 s (117), graphics memory 2.9 GB. Part of the gain is a cooler card. In eight moments side by side I saw no difference in the mouths. New: `lips.py learn PERSON` fills the store once when the clip arrives, so the first video is fast too (written, not run yet).

**B, trial 37: passes.** 398 takes: same verdict on 397 (99.7 %; the one that differs is a Spanish take the processor rejected), accent share identical on all 159 Spanish ones. 5.3 to 1.3 s a take in English, 6.5 to 1.9 s in Spanish, with all three runs sharing the machine. Memory of the checks 1.7 GB. On by default when 2.5 GB are free, otherwise the processor.

**C, P83 step 1: fails, closed.** Guessing what the sound changes in the first pass from the nearest sounds of five other videos explains 10 % (8 neighbours) to 15 % (16), a straight-line fit 20 %; the rule was 70 %. Even the frame before explains only 30 %, so this difference changes quickly from frame to frame. What depends on the footage can be copied from earlier videos, the mouth movement cannot.

**D, P85b: passes and is on by default (`cut_decode`).** Whole lip step of `v18p3` with the same start: 456 pictures, mean difference 0.18 of 255, worst picture 0.57, colour shift at most 0.04. The step took 82 s against 99 s although the card was hotter in this run (the network, same work, took 230 s against 194 s); in turns on one card it is 29 % less.

**E, P86, first run not valid:** the new clips used the free face finder, the base InsightFace, so the faces were cut out differently (the skin script stopped on exactly that). Repeated with the same finder as `p86b`; the numbers of the first run (opening -0.022, LSE-C -0.33) are not used.

**E, P86 repeated with the same face finder (`p86b`): fails, closed for good.** Four practice clips, 4 passes, against the base:
| | base | forehead cut, fixed averages | limit |
|---|---|---|---|
| opening | 0.176 | 0.158 | 0.166 |
| closed share | 0.160 | 0.130 | 0.130 (just outside before rounding) |
| LSE-C | 7.69 | 7.31 | 7.39 |
| finest / medium detail | 0.767 / 0.895 | 0.759 / 0.891 | 0.717 / 0.845 |
| boil | 0.705 | 0.687 | 0.605 to 0.805 |
| skin, largest shift per person | | 1.0, 0.8, 1.0, 2.6 | 1.0 |

The averages did explain a part: the darkest chin went from up to 13 of 255 (P51) to a mean shift of at most 2.6, and the lips close more often than in P51 (0.130 against 0.079). But the network also looks across the whole picture in its attention layers, and there the forehead is missing. In the picture decoder that matters little, in the lip network it does.

**B in real use:** the six Spanish lines with 3 takes wanted and the checks on the card: 138 s against 284 s (6 takes wanted, checks on the processor). All six kept lines right, Spain share 1.00, likeness 0.68 to 0.76. Highest graphics memory of the whole card 4.5 GB.

**F. Pasting.** Only the part of each picture the face covers, several pictures at a time (`harness/product/fast_paste.py`): 120 pictures in 1.5 s against 9.7 s, largest difference 2 of 255, 0.0035 % of the values differ. The whole step (reading, pasting, writing 447 pictures) 27 s against 64 s.

**Learning a person once** (`lips.py learn me45f`): 93 s for the 234 frames that were still missing, file 93 MB for the whole 45 s clip.

## The whole Spanish video from text to file, one command
| | `v18es` | `v19es` |
|---|---|---|
| Voice (6 / 4 takes wanted) | 284 s | 193 s |
| Everything after it | 700 s | 475 s |
| **Together** | **984 s (16.4 min)** | **668 s (11.1 min)** |

`v19es`: 3 passes, full store, voice checks on the card, decoder with fixed averages. The quicker pasting came after this run; it takes 37 s off, so about 10.5 min (calculated). The card was hot from the start (the learning step ran just before) and paused 23 times.
**Lips, face clips only, SyncNet:** `v18es` LSE-C 6.59, `v18p3` 6.59, `v19es` 6.61, offset +1 for all three. One person, one text. The owner's eye is open: 3 passes become the default only on their yes.

**Where the time goes now:** the network 247 s, of which about 170 s is work and the rest waiting for the card to cool; decoder 81 s; voice 193 s; export 26 s.
