# P54. Everything that passed, together: 7 passes and the 1.27 GB file

Written 2026-12-25, 10:30, while the first practice clip was being made and before any of them was scored or looked at.

**Why.** The owner wants fewer gigabytes first, less time second, and lips that do not get worse. Practice (doc 57) left two savings standing: 8-bit weights (P53 `q8`) and 7 passes on NVIDIA's list with DPM-Solver++ (P50 `ays7`). Both are known tricks; no claim of newness. Losses can add up, so the pair is judged as one product against the **20-pass, 16-bit** version, not against each other.

**This is a test of a package, not of one change.** It says whether the package is good enough. If it fails, the parts are tested one by one.

**Loader.** `LS_SMALL=.../unet_q8.pt` reads the small file; the 5 GB file is not opened. Check: one P53 clip made again from the small file must be the same picture bit for bit.

## Practice: en_kendra_1, en_william_3, enph05hb, en_omar_2, same seed
Goes on if, on the means against **20 passes** (`p41_shift`), the package stays inside all limits: opening at most 0.01 lower, LSE-C at most 0.3 lower, fine and medium detail at most 0.05 lower, boil within 0.10, stuck at most 0.03 higher, border jump at most 0.10 higher, and stills show no new fault. These clips were used to choose the parts, so they support no claim.

## Stage 2, to be audited before any of its clips
- **Clips:** the 28 P41 clips (6 known people, 3 s). None of them was used to choose 7 passes or 8 bits. 20-pass and 10-pass runs exist.
- **Measures:** same script, limits and two intervals as P46 stage 2 with its amendment (`p46_held.py`), package minus 20 passes. Detail limit stays at the stricter -0.03 for "inside"; between -0.03 and -0.05 is reported as "a visible-size loss accepted for size".
- **Skin colour**, new, because it moved in P50: mean of the repainted area against the 20-pass clip per clip and channel, and the distance to the real footage on two cheek patches for both versions. Reported; a mean move of more than 3 of 255 away from the footage counts as outside.
- **Eye:** 12 blind pairs, 2 per person, package against 20 passes, seed 5400, "which looks more real, A, B or same". Dropped if 20 passes lead by 4 or more pairs or a glaring fault is named only in the package in 2 or more pairs. Best possible outcome: "no clear loss seen".
- **Time and memory:** 4 clips, 20-pass / package / package / 20-pass back to back, laptop kept awake, nothing else running. Then one 8 s clip with the program limited to 3.5 GB (`LS_CAP_GB=3.5`).
- Limits of the claim: one seed, 6 known people, 3 s clips, one graphics card.

## Note before stage 2 (2026-12-25, 10:45)
P48 showed a fault outside the face (a collar turned into skin) that no score saw. So for the package, whole finished frames of all practice clips and of one clip per person in stage 2 are looked at too, and the change outside the face outline is measured against the 20-pass version.
The first practice clips were made at 12 % processor speed (standby, see doc 57): their times are not used.

# Amendment 1 (2026-12-25, 10:45), after an independent design audit (GO WITH CHANGES), before any of the 28 clips and before the package practice was scored
1. **Outcomes.** Any mean outside a limit: the package is dropped and its parts are tested one by one. All means inside but an interval crossing a limit: "undecided" for that measure, said so in every report; the eye test still runs. Finest and medium detail: limit on the mean -0.05 (the owner's rule for a real saving), but only better than -0.03 may be called "inside"; between the two is "a loss accepted for size".
2. **Skin colour.** Mean over the repainted area (paste mask as weight), package minus 20 passes, per clip and channel, then the mean per person. Outside if any person's mean in any channel is beyond **1.5** of 255 and further from the footage than the 20-pass version. Distance to the footage: two fixed cheek patches of the face crop (height 0.45 to 0.60, width 0.27 to 0.33 and 0.67 to 0.73). My first limit of 3 was written after I had seen shifts of 2 to 3 and would hardly ever have failed. Script: `harness/eval/p54_extra.py`.
3. **Too open is also wrong.** Share of closed frames (`closed`) at most 0.03 lower. The distance between the clip's opening and the footage's opening at most 0.01 larger (mean of the clips). 7 passes opened more in practice.
4. **Border:** besides the average, the worst of offsets 0, 4, 8, 12 may be at most 0.10 higher than the worst of the 20-pass version. All 16 are reported. With 7 passes the four positions are used 2, 2, 2 and 1 times.
5. **What differs between the arms:** number of passes (7 / 20), solver (DPM-Solver++ / DDIM), noise list, first pass told 999 instead of 951, weights 8-bit instead of 16-bit. Nothing else; checked by script against `p41h.json`.
6. **Time:** the small file counts for a whole program run, so the order is 20 passes / package / package / 20 passes in four separate runs of the same 4 clips, each after one warm-up clip that is thrown away. Load time and seconds per network run reported. Practice times are not used.
7. **Memory:** the limit only covers the main program's own memory (PyTorch), is set after loading, and leaves out the face finder. So the whole card is logged as well. Allowed sentence: "fits in 3.5 GB of PyTorch memory, whole card at most X GB". Not allowed: "runs on a 4 GB card".
8. **Eye:** clips not used in the 12 pairs of P46, except one of en_kendra, who has only one left. Both sides pasted with the face-outline paste (doc 56, P48b), because that will be the standard.
9. **Record keeping:** the loader stops if any part of the network is missing; every run folder gets a `run.json` with all settings.
10. **Limits of the claim, added:** fewer than 30 clips; this set is used for the third time; 13 of the 28 clips show people who are also in the practice clips; one rater. With 12 decided pairs, two equal versions would be dropped by chance 19 % of the time, and a true 70 % preference for 20 passes is caught 72 % of the time (worked out by the auditor).

## Practice result (2026-12-25, 10:51): goes on
4 clips, package against 20 passes with 16-bit weights (`results/p54/practice_*.txt`):
| | 20 passes, 16-bit | 7 passes, 8-bit | limit |
|---|---|---|---|
| lip opening (footage 0.208) | 0.169 | 0.174 | 0.159 |
| opening, distance to footage | 0.057 | 0.051 | 0.067 |
| closed share (footage 0.176) | 0.167 | 0.160 | 0.137 |
| LSE-C | 7.71 | 7.73 | 7.41 |
| finest / medium detail | 0.778 / 0.896 | 0.775 / 0.901 | -0.03 |
| boil / stuck | 0.683 / 0.025 | 0.700 / 0.038 | within 0.10 / +0.03 |
| border, average / worst position | -0.013 / 0.025 | 0.003 / 0.082 | +0.10 each |
| largest skin shift of a person | | 0.93 of 255, towards the footage | 1.5 |

Small-file check: bit for bit the same pictures as the live 8-bit version. Two whole frames per clip looked at: no difference, no fault around the face. Memory 2.65 GB used, 3.10 held. 172 to 186 s per 3 s clip, but my checks used the processor meanwhile, so this is not the time claim.
The 28 clips started at 10:52.

# Stage 2 result (2026-12-25, 12:35): all means inside, one measure undecided
28 clips, 6 known people, 7 passes and 8-bit file minus 20 passes and 16-bit (`results/p54/held_*.txt`). A = clips drawn at random, B = people drawn at random.
| | 20 passes | package | difference | widest interval | limit | outcome |
|---|---|---|---|---|---|---|
| lip opening (footage 0.244) | 0.211 | 0.219 | +0.008 | +0.000 to +0.015 | -0.01 | inside |
| opening, distance to footage | 0.042 | 0.036 | -0.005 | -0.014 to +0.004 | +0.01 | inside |
| closed share (footage 0.081) | 0.088 | 0.079 | -0.010 | -0.023 to +0.003 | -0.03 | inside on the mean, but **ig_valentine's lips never close with the package** (0 in all 5 clips; 20 passes 0.032, footage 0.013) |
| LSE-C | 6.50 | 6.56 | +0.06 | +0.01 to +0.14 | -0.3 | inside |
| finest detail | 0.703 | 0.704 | 0.000 | -0.016 to +0.016 | -0.03 | inside |
| medium detail | 0.859 | 0.865 | +0.007 | -0.005 to +0.018 | -0.03 | inside |
| boil | 0.750 | 0.755 | +0.005 | -0.004 to +0.014 | 0.10 | inside |
| stuck (24 clips) | 0.036 | 0.022 | -0.018 | -0.076 to **+0.041** | +0.03 | **undecided**: covers only 5 people (all of en_kendra and en_william_2 have no moving frames); the width comes mostly from one clip, en_william_3 |
| border, average | 0.050 | 0.069 | +0.019 | +0.012 to +0.028 | +0.10 | inside, but a steady small rise in all 6 people |
| border, worst of 0/4/8/12 | 0.133 | 0.150 | +0.017 | no interval made | +0.10 | inside; **but position 8 alone rises by 0.11** (-0.02 to 0.08) |
| skin, largest person mean | | -1.06 of 255 | | | 1.5 | inside; 4 of 6 people move further from the footage (en_omar most, 3.04 to 3.39), 2 nearer |

Averages per version are over clips, differences over people, so they do not always subtract exactly. Measured without a limit: skin detail -0.007 (lower in 21 of 28 clips), gloss +0.017, boil higher in 20 of 28.

Allowed wording: "On 28 three-second clips of 6 known people, one seed, no average got worse by more than limits we set ourselves and never checked against the eye. Skin sticking is undecided, block-border jumps rise slightly, and nobody has judged it blind." Not allowed: "better than 20 passes" (the test was built to look for a loss), "no visible loss" (nobody has judged it blind yet).
Still to come: whole frames of one clip per person, time and memory, change outside the face outline, 12 blind pairs.

**Independent result audit (2026-12-25): SOUND WITH CORRECTIONS.** All 28 pairs match, settings as declared, means and intervals recomputed and equal (border and skin values only read, not recomputed). Its corrections are worked into the table and wording above: the rise at position 8, the lips of ig_valentine that never close, the true reason for "undecided", skin moving away from the footage in 4 of 6. Not followed: rule order, the clips were scored before whole frames were looked at. Other weak points: this set is used for the third time, 13 of 28 clips show practice people, no credit to either part of the package alone.

## Time and memory (2026-12-25, 12:36 to 14:39)
Same 4 clips of 3 s, whole run per clip, cooling pauses included, warm-up clip thrown away:
| block | version | seconds per clip | mean |
|---|---|---|---|
| 0 | 20 passes, 16-bit | 405, 400, 424, 424 | 413 |
| 1 | package | 183, 171, 190, 193 | 184 |
| 2 | package | 209, **279, 374, 345** | **302** |
| 3 | 20 passes, 16-bit | 438, 417, 425, 429 | 427 |

**Block 2 is disturbed and is not thrown away.** From about 13:33 the graphics card worked only about 40 % of the time instead of about 60 %, at the same clock speed and temperature: longer cooling pauses. Cause not known (another program warming the laptop, or less air, would do this).
- All 8 package clips: 243 s against 420 s, **42 % less time**. Block 1 alone against block 0: 55 % less. The 28 clips of stage 2 took 153 to 189 s each, which agrees with block 1.
- Said outside: "about 3 minutes for 3 seconds when the laptop stays cool, up to 6 minutes when it does not; before, about 7". **Repeat of the package block (15:00 to 15:15, added afterwards because block 2 was disturbed): 174, 171, 182, 175 s, mean 176 s,** so 57 % less time than the two 20-pass blocks when nothing disturbs. All 12 package clips together: 221 s, 47 % less.
- Network runs per clip 40 instead of 115. Loading the program 11 s.

**Memory, 8 s clip, 200 frames:** with the program limited to 3.5 GB it finishes in 402 s (cooling pauses included), 3.08 GB held, whole card at most 3.58 GB (the 3 s clips: at most 3.67 GB, against 4.89 GB for the 20-pass version). Limited to 2.8 GB it **fails** (out of memory). Length does not change the memory needed. Allowed sentence: "fits in 3.5 GB of PyTorch memory, whole card at most 3.7 GB".

**The 8 s clip looked at (package, face-outline paste, one clip, known person, speech from the P37 rehearsal, not what the footage says):** nothing outside the face outline changes. No drift: colour distance to the footage stays level over the four 2 s parts. No clear jump at the block borders (the pattern over the 16 positions follows the footage's). But the mouth area is softer than the footage, more so after the first 2 s (sharpness 0.93, then 0.84, 0.82 and 0.83 of the footage), and a few frames with fast head movement have a clearly blurred beard. Whether the 20-pass version does the same is being checked.

## Whole frames and blind pairs (2026-12-25, 14:50)
Whole finished frames of one clip per person, three frames each, 20 passes next to the package, both with the face-outline paste: no fault seen around the face in any of the 18 frames, and the picture outside the face outline is the same in both (difference at most 0.001 of 255). Stills only.
12 blind pairs sent (seed 5400: en_kendra 1, 4; en_omar 0, 2; en_william 3, 1; ig_valentine 4, 3; presenter 0, 3; tw_raphael 3, 0). Keys closed until the owner has answered. In the presenter pairs the bottom edge of the crop runs past the video and shows stripes, the same on both sides.

## The 8 s clip with 20 passes (2026-12-25, about 14:55)
Same clip, same examples, 20 passes with 16-bit weights: 984 s (processor partly busy, not a time claim). Sharpness of the mouth area against the footage: 0.839 with 20 passes, 0.837 with the package, and the same in each of the four 2 s parts within 0.003. The worst frames are the same ones and look alike. **So the softness comes from the method, not from the saving.** One clip.

## The owner's own clip with the small version (2026-12-25, 15:55)
First 14.5 s (363 frames, 720x1280), same example frames and sound as the 20-pass clip of 2026-12-24: 702 s instead of 1593 s (two single runs on different days), 3.3 GB of graphics memory held instead of 4.6. Seven stills next to each other: no difference I would name. Sent to the owner as one blind pair, key closed; it is outside the 12 pairs and does not count for their rule. The clip stays on the laptop.

**Owner's answer on their own clip:** first said B, then settled on A, the 20-pass version: "B has a little bit too much diffusion, while A I still see clear." So on this pair the original wins and the small version is named as softer. Measured afterwards, the detail in the mouth area does not show it: finest 0.591 (20 passes) and 0.598 (package) of the footage, medium 0.768 and 0.784. Either the ruler misses what the owner sees, or the choice was close to chance. One pair, outside the 12, so the drop rule does not move; the 12 pairs decide.

## Blind answers (2026-12-25, evening): not dropped, with a small lean to the original
12 pairs (`results/p54/blind_owner.csv`): 20 passes 3, small version 1, same 8. The original leads by 2; the drop line was 4. No glaring fault named only in the small version ("less diffusion" on the 20-pass side of pair 6, once). **So by the rule set beforehand the small version stays.**
Read with care:
- Pairs 8 to 12 were not rated one by one ("I'm not gonna go ahead, they all look extremely similar"). They count as "same", but tell less than a real answer.
- The owner found the videos low in quality and could not tell diffusion from bad video. The pairs were shown at 640 pixels and compressed twice, partly from soft footage. That hides small differences, so the test was weaker than planned. Next time: full size, one compression, sharp footage only, fewer pairs.
- With their own sharp phone clip, outside the 12, the original won and the small version was called more diffused. Together 4 to 1 with 8 same. That is no proof (p = 0.38) but it always points the same way.
Allowed: "one viewer saw little or no difference in most of 12 blind pairs". Not allowed: "no visible loss".
