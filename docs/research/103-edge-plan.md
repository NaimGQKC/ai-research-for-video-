# 103. Back to the thesis: quality video on hardware people already own (29 December 2026)

Owner: the point was video on a laptop, computer or iPhone you already own; test for smaller hardware; slow is acceptable.
Today's product needs an NVIDIA card (about 6 GB, only ever tried on 8 GB). That breaks the thesis for most people.

## What we already measured (16 December, stock face, this laptop)
| Lip model | Picture size | Card memory, peak | Note |
|---|---|---|---|
| LatentSync 1.6 (today) | 512 | about 5 GB | best by the owner's eye |
| LatentSync 1.5, 8-bit weights | 256 | 2.1 GB | scores as 16-bit on 2 clips; teeth "look strange" to the owner |
| MuseTalk 1.5 | 256, one call per frame | 7.3 GB as run then (not trimmed) | owner: about 5/10; tighter paste was clearly better later |

Never measured: any of them on the processor alone, on a 4 GB card, on a Mac or on a phone.

## Tests, with the pass marks written now
1. **Processor only** (one piece of each lip model and one spoken line, then worked out for a video with 13 s of face).
   Under 1 hour: usable on any laptop. Under 8 hours: an overnight mode. Over 8 hours: dropped.
2. **Small card:** the lightest model that passes test 3, with card memory capped at 4 GB. Pass: finishes, peak under 3.5 GB.
3. **Is the lighter picture good enough?** Same line, same footage, today's model against each lighter one, full size, names hidden.
   Pass: the owner says "I would post this" for the lighter one. Losing the side-by-side is allowed; being unpostable is not.
4. **Phone:** nothing to run here. The scout (doc 103-scout) says which route could be tested without a phone first.

Rules: one change at a time; times are from this laptop's processor (i7-10875H, 2020), a modern one differs;
a time worked out from one piece is an estimate and is marked so.

## Quality ladder (written before running, 29 December)
Asked by the owner: how low can the lip step go? Script `harness/eval/ladder.py`. Same two lines, footage, voice and seed.
| Rung | Lip model | Passes | Rough share of today's lip computing |
|---|---|---|---|
| big4 (today) | LatentSync 1.6, 512 px | 4 | 1 |
| big2 | same | 2 | 1/2 |
| big1 | same | 1 | 1/4 |
| small4 | LatentSync 1.5, 256 px | 4 | about 1/4 (to be timed) |
| small2 | same | 2 | about 1/8 (to be timed) |
| muse | MuseTalk 1.5, tight mouth paste | one call a frame | smallest (to be timed) |

Judged by the owner's eye, names hidden: "which of these would you still post?" The lowest rung that gets a yes sets the light level.
One footage, one line: enough to drop rungs, not to prove one equal to today's.

## Result of test 1: processor only (29 December)
One block of each model with the graphics card hidden (i7-10875H, 8 threads, 32-bit numbers), then worked out for 13 s of face (325 frames). Lip network and picture decoder only: no voice, face finding, pasting or captions.
| Lip method | One piece of the network | Picture, per frame | 13 s of face | Peak memory |
|---|---|---|---|---|
| MuseTalk 1.5 (256 px) | 7.5 s / 8 frames | 2.5 s | about 19 min | 7.4 GB |
| LatentSync 1.5 (256 px, 4 passes) | 34.5 s / 16 frames a pass | 2.4 s | about 62 min | 10.9 GB |
| LatentSync 1.6 (512 px, 4 passes, today) | 129.9 s / 16 frames a pass | 9.0 s | about 3.9 h | 13.4 GB |
Against the marks: none of the two LatentSync versions is under 1 hour; today's is under 8 hours, so an overnight mode is possible on paper.
Weak points: reckoned from one block, never run end to end; no long-run heat; weights were unpacked to 32-bit all at once, which is why memory is high (unpacking layer by layer would lower it, not done); an 8 GB laptop would not fit as measured.

## Ladder run (29 December), awaiting the owner's eye
326 frames of face drawn per rung on the RTX 2080 Super; "network" is the lip network alone, "all" includes loading and pasting (guard pauses possible).
| Rung | Network | All | Card memory | What I saw in mouth stills |
|---|---|---|---|---|
| big4 (today) | 289 s | 446 s | 3.5 GB | the reference |
| big2 | 148 s | 314 s | 3.5 GB | close to big4 |
| big1 | 77 s | 233 s | 3.4 GB | shiny, speckled lower lip |
| small4 | 47 s | 149 s | 3.3 GB | softer, few teeth, hair on the upper lip stronger |
| small2 | 20 s | 114 s | 3.3 GB | like small4 |
| muse (tight paste) | - | 243 s | not logged | ghost of the old lower lip when the filmed mouth was open |
| musefull (standard paste, added after seeing the ghost) | - | 253 s | not logged | no ghost, smooth and pale, small mouth movement |
Fault found and fixed before showing: the partial picture decode is built for 512 px and left grey blocks in the 256 px model; it is off for small4/small2.
The clip's first 6 s, names hidden: `ai-video-work/ladder/ladder.mp4`, key in `KEY_private.json`.

## Ladder, second round (written before running)
Owner: give the small models today's tactics, or the judging is unfair. Checked: LatentSync 1.5 rungs already had all of them (same code, mask and paste). MuseTalk did not. It now gets: (a) boxes smoothed over 5 frames, (b) the reference picture from another, open-mouth frame (the old mouth is then fully hidden), (c) the same paste as the others, with today's head tracking and face outline; its colours are matched on the forehead it only copies.
The two earlier MuseTalk rungs (its own pasting, tight and standard) are replaced by this one. P12 had found (b) made no difference to lip closure; it is included because the owner asked for the same treatment.

## Ladder, first blind result (29 December)
First blind result on the quality ladder (owner, one 6 s clip, seven rungs): order F > B > A > E > G, the rest unusable; would post B, F or G. Unsealed: F = big1 (today's model, ONE pass), B = big4 (today), A = small4, E = small2, G = big2, C and D = MuseTalk (its own pasting). F was called surprisingly good on the lips. Complaint: in some too much of the face is softened. One clip, one viewer: it can drop rungs, not prove one pass equals four.

## Third round (written before running)
Same drawn faces, pasted on the mouth and chin only (cheeks and nose stay filmed), for every rung alike; today's big4 kept as it is as the control. One change: the paste.

## Ladder, second blind result
Second blind result on the ladder (same clip, mouth-and-chin paste, new letters): A > F > G > D > B > E > C; C unpostable, B and E weak. Unsealed: A = big2 narrow, F = big1 narrow (1 pass), G = big4 as it is today, D = big4 narrow, B = small4, E = small2, C = MuseTalk. F: strong lips, but once the lower lip switched colour. Over both rounds the 512 px model with 1 or 2 passes was never below today's by a clear margin; the 256 px model and MuseTalk are dropped. Still one clip and one viewer.

## Lip colour jumps (rule written before the repair)
Measure (`harness/eval/lip_colour.py`): mean lip colour in each frame (lips found by the face parser), distance from the middle colour of the 9 frames around it.
| Lower lip, same clip | typical | frames over 5 units (of about 327) |
|---|---|---|
| footage (real) | 0.7 | 11 |
| today, 4 passes | 0.7 | 1 |
| 2 passes | 0.8 | 2 |
| 1 pass | 1.8 | 10 |
Repair tried: each lip held at the middle colour of the 9 frames around it (after drawing; no extra lip-model work).
Pass: 1 pass after repair at typical 1.0 or lower and at most 2 frames over 5, and the owner sees no switch and no new fault.

## Success bars (proposed to the owner, 29 December; not yet chosen)
Quality for every bar: the owner would post it. 1) NVIDIA 6 GB or more, under 10 min a video. 2) NVIDIA 4 GB, under 20 min. 3) No graphics card, 16 GB memory, under 2 h or overnight (proposed as "success"). 4) No graphics card, 8 GB, overnight. 5) Recent iPhone, under 30 min.
Processor-only estimate for 13 s of face, from the measured block: 4 passes 3.9 h; 2 passes about 2.3 h; 1 pass about 1.6 h (182 min of network divided by 2 or 4, plus 49 min of picture decoding).

Result: Lip colour repair (each lip held at the middle colour of the 9 frames around it, after drawing) on the 1-pass version: lower lip typical colour distance 1.8 -> 0.3, frames over 5 units 10 -> 0 (today's 4 passes: 0.7 and 1; footage: 0.7 and 11). Passes the number mark written beforehand; not yet judged by eye.

## Success bar (chosen)
Success bar chosen by the owner (29 December): any 8 GB laptop, no graphics card; overnight is fine; quality unchanged (the owner would post it). Gaps as measured: lip step about 13 GB of memory and voice step 6.9 GB on the processor (doc 58), against perhaps 4.5 GB free on an 8 GB Windows laptop (estimate); the program also assumes an NVIDIA card in places. Steps run one after another, so each must fit on its own.

## Correction: the 13 GB memory figure
Withdrawn: "the lip step needs about 13 GB of memory on the processor" (told to the owner 29 December). The test script built the model and then read a second full copy while loading, both in 32-bit numbers, and did not use the compressed 8-bit file; the peak it printed was that loading moment. What the step needs on the processor is not yet measured.

## Pair test
Pair test drawn (three new lines, one Spanish; today's 4 passes against 1 pass + mouth-and-chin paste + colour repair) and sent with names hidden; answers open. Network time 437 / 375 / 560 s against 121 / 89 / 138 s (3.6 to 4.2 times less); the whole lip step 665 / 575 / 838 s against 339 / 300 / 410 s (about 2 times less), because turning the drawing into pictures and the other work do not shrink.

## Voice memory without a graphics card (29 December, `harness/eval/cpu_mem.py voice`)
One ~7 s English line, one run each. "Held" includes the model file read from disk; "asked" is what the program reserved.
| Setting | Most held, GB | Most asked, GB |
|---|---|---|
| today (6-bit model, 30 s voice sample) | 6.94 | 6.35 |
| memory saver option; smaller working areas | 6.94 to 6.95 | 6.35 to 6.65 (sound identical: the options change nothing) |
| 16-bit cache | 6.92 | 6.33 |
| smaller number types | 6.50 | 5.91 |
| 4-bit model (failed the quality mark in doc 58) | 6.08 | 5.90 |
| 17 s sample | 6.36 | 5.77 |
| 10 s sample | 5.84 | 5.21 |
| 10 s sample + smaller types + 16-bit cache | 5.67 | 5.07 |
| 10 s sample + 4-bit + smaller types + cache | 4.84 | 4.66 |
Over time: loading the model takes 2.9 GB, reading the 30 s sample lifts it to 5.4 GB, speaking peaks at 6.35 GB. No quality judged: shorter samples and smaller types change the voice and need the owner's ear.

## Chin fault (owner, 29 December): rule written before the fix
Owner: a split-second wrong chin, "I see it clearly in 1a"; B above A in all three pairs, "always cause of the same thing". Unsealed: A = 1 pass, B = today.
Cause found: where the filmed mouth was wide open, the real chin tip sticks out below the hidden area; the model sees it and leaves a blob under the new chin. It is in today's version too, weaker.
Change (one only): the hidden area reaches 6 % of the face height further down (`LS_MASK`). Test: the bread line, 4 passes, today's paste.
Pass: no blob at frames 80 to 86, no new fault on neck or collar, and the owner's eye.
Note: the pair test changed three things at once (passes, paste, colour repair), so it cannot say whether 1 pass alone is worse.

## Mouth memory without a graphics card
Mouth step run without a graphics card for the first time (one short block, 1 pass, `harness/eval/cpu_mem.py lips`): finished; most held 5.19 GB, most asked 6.77 GB (PyTorch built for graphics cards already asks for 1.7 GB at start). The drawn faces look like the card's by my eye; the owner has not judged them. Held memory rises from 1.6 GB to 5.2 GB inside the drawing model. Times not usable (other checks ran alongside).

## Pair test, answers
Pair test unsealed: A = 1 pass, B = today; owner preferred B all three times, naming a chin fault. Three things differed (passes, paste, colour repair), so it does not show that 1 pass alone is worse. The owner also rejected two of the research points (post kinds: the writer already has eight; measuring posted videos: not needed now).

Result, 6 % lower: **fail**. The blob at frames 80 to 86 went, but the model painted a grey patch on the neck (the hidden area reached the bottom edge of the face picture, so it had nothing below to go by). Pasting back only today's area did not help: the patch is in the drawing. Next, same rule: 3 % lower, drawn that way, pasted back as today.

Result, 3 % lower: Chin fault. Hiding 3 % more of the face bottom before drawing (paste area unchanged, 4 passes, bread line): the blob at frames 80 to 86 is gone and no new neck or collar fault is visible in the frames that differ most (my eye, one line, one face). Hiding 6 % more failed (grey patch on the neck: the hidden area reached the edge of the face picture). Owner's verdict pending (hidden-order pair sent).

Chin pair, owner's answer: both look great; a very small chin jump remains, 'slight' in B (the fix) and 'a bit' in A (today). So the fix removes the blob but not the jump the owner still sees: no win by eye on that. It is now the default for the 512 model anyway (no harm seen; a 16-frame run with no settings redraws the strip below the old hidden area; saved per-person pieces are remade, key v2).

Remaining small chin jump, not found yet. Ruled out: the filmed chin showing through the soft paste edge (new drawing covers its bottom edge fully in all 350 frames); block borders (jerk there 0.63 against 0.70 elsewhere). By landmarks the drawn chin jerks less than the filmed one (11 one-frame jerks against 33), and stills of the six worst moments show nothing wrong by my eye. Next: the owner names the second.

Chin closed by the owner: no longer sees a jump; they think it was their own Adam's apple going far. No open chin fault.

Voice memory on the processor, voice print only (`x_vector_only_mode`, the sample is not read as sound codes), one 8.5 s line, one seed: held 5.60 GB (today 6.94); with smaller weight types and 16-bit cache 5.31; with the 4-bit file as well 4.54 (the 4-bit file failed the word mark in doc 58). Words right in all four (the checker tripped on flour/flower only). Likeness score to the sample: today 0.88, print only 0.79, 0.78, 0.76, so the owner's ear decides (hidden-order clip sent). Peaks here are in units of 10^9 bytes, as in the earlier voice table.

Voice ear test, unsealed: A = voice print only (5.60 GB), B = print only + 4-bit + smaller types + cache (4.54 GB), C = today (6.94 GB). The owner: all three sounded like them. One line, one seed. Not yet adopted: the 4-bit file failed the 30-take word mark before, so a word test comes first.

Voice word test (`harness/eval/print_words.py`, 10 English lines x 3 seeds, graphics card, mark set before: 28 of 30). Today 28, voice print only 29, voice print only + 4-bit 30: all pass. Likeness score 0.78, 0.74, 0.72. The 4-bit file that failed before (25 of 30) passes without the sample codes. Not tested: Spanish, excited delivery, a longer ear test. Not switched on.

First whole video with no graphics card (LS_CPU=1, one English line, 2.6 s, face all the time, light mouth setting): 3964 s, of which mouth 3782 s. Other tests ran beside it for part of the time, so the time is pessimistic. Peak per program (GB): voice server 7.33, voice script 3.61 (both at once: 10.9, the old order, before they took turns), word timing 3.52, mouth 5.88. Frames viewed beside the card version: same quality (different voice take, so no number compares them fairly). Rough estimate for 10 s of face: 4 hours. Voice splits tried: decoder in windows 6.98 GB (no gain), not streamed 9.19 GB (worse).

Smaller voice model (0.6B Base q8, 1.99 GB download) with no graphics card, one line, peak GB: with the sample read 6.17, voice print only 4.67, plus smaller types and cache 4.36, against 4.54 for the 1.7B with the same tricks. Saves 0.2 GB, so no reason to change the voice the owner chose. With voice print only the weights are 1.18 GB of the peak (talker 0.82, decoder 0.25, encoder 0.07, speaker 0.05): most is working memory, and the program's log does not say where. Also: voice and word checker now take turns on the processor (voice_lines alone, 121 s): peak of the step 8.0 GB, before 10.9. So the word checker (3.6 GB) no longer sets the peak; replacing it would not lower it.

Light voice (`VOICE_LIGHT=1`, off by default: voice print only, 4-bit file, smaller cache and weight types), picked as the app picks, graphics card. English hook with the excited sample: 12 of 12 takes right both ways, likeness about 0.86 today and 0.81 light. Spanish: 4 of 4 both ways, likeness 0.76 and 0.69, Spanish-from-Spain sounds 0.67 to 1.00 and 1.00, but the light takes are much slower (5.4 to 5.8 s against 3.5 to 4.7 s). Spanish has no 4-bit trained file: memory with no graphics card 6.19 GB today, 5.46 GB light. Blind clip of 4 sent to the owner; no verdict yet.

Mouth memory, no graphics card. Failed: feeding the picture and attention layers 4 of the 16 frames at a time gave the same numbers but no saving (16-frame test 5.40 GB held, 5.19 before); not kept. Traced: one network call rises from 0.55 to 4.18 GB held, top in the widening (feed-forward) layers of the full-size blocks, in both the frame and the time halves. Running those layers 4096 points at a time: 3.49 GB, numbers within 2e-5, same time.

Light voice, unsealed: the owner picked A and C ("probably"): A = English light, C = Spanish today. One line per language, weak. Light voice now on by default for English with no graphics card only; the card path and Spanish are unchanged.

The owner: the light Spanish take (D) was not bad, only slow, and they would accept it to save memory. So the light voice is now on with no graphics card in both languages, and light Spanish is played up to 1.2 times faster, pitch kept: the four takes went from 5.4-5.8 s to 4.5-4.9 s. One faster line sent to the owner to check the speed.

Mouth, whole step, 16-frame test with the widening layers 4096 points at a time: 4.51 GB held, 6.05 asked (before 5.19 to 5.40 and 6.77 to 6.93). Time estimate rechecked from the long run (3764 s, 66 frames, 57 s a frame): drawing 38, decoding 10.5, encoding the footage 5.3 s a frame. A 20 s video with 10 s of face, 3 passes: drawing 2.6 h, decoding 45 min, encoding 20 min, voice about 15 min: about 4 h; 4 passes about 5 h; 1 pass about 2 h (quality at 1 pass not settled). Captions, pictures and export take seconds. Short runs made alone show the same per-step times, so the long run was not much slowed by other tests.

The owner on the sped-up light Spanish line (E): not loved, something "gassy" (their word). Speed-up removed (a likely cause, not shown: it was also a different take from D). Rule now, no graphics card: English light; Spanish light only on a machine with under 12 GB of memory, otherwise the full voice.

Owner on the 1 pass clip (19 s, sent alone, not blind): "pretty good", would go with 1 pass; wants to see what 2 adds. No graphics card now draws in 1 pass; with the card nothing changed. One clip, one person: weak. Estimate for a 20 s video with no card at 1 pass: about 2 h.

Owner on the 2 pass clip of the same line (not blind): worth it, "it fixes something on the lips that makes it better". No graphics card now draws in 2 passes (999, 500). Estimate for a 20 s video: about 3 h.

Tiny picture decoder (TAESD, MIT, 10 MB; LS_TINY) tried on the 1 pass clip, graphics card, one clip: mouth crop differs from the normal decoder by 2.9 of 255 per pixel on average; lips slightly pinker in stills, owner: "digestible". A per-frame colour correction fitted outside the mouth did not help (3.1 of 255) and was removed. Time saved without a graphics card not yet measured; the video has not been judged yet. Three research notes on speed: docs/research/104a, 104b, 104c (no lighter model as good was found).

OpenVINO 2026.4 on the processor (i7-10875H), one full-size call of the drawing network, fresh process each: app today 66 s / 3.5 GB; OpenVINO 16-bit file 53 s / 14.6 GB (same output); with NNCF 8-bit matrix weights 54 s / 13.0 GB (output differs more, 0.0084). On the built-in Intel UHD graphics the model crashed while loading (exit 139). Failed: 1.2 times faster for about 4 times the memory; the app is unchanged.

Owner on the tiny-decoder 1 pass clip: teeth great, lips good, but the chin with slight stubble looks wrong; the sound stops and starts. Found: (1) 1 pass leaves pink blotches and a ragged chin edge, gone at 2 passes; (2) 2 and 4 passes wipe the stubble smooth (grain 1.18 against 1.76 real, frame-to-frame change 1.00 against 2.16); (3) the test clips had exact silence between sentences (the app's build.py already fills it with room noise; test clips skip that step). Trial: harness/eval/stubble_try.py lays the fine grain of the filmed chin, warped by smoothed optical flow, onto the drawn chin below the lip (grain 1.62, change 1.90). One clip, one face; the owner has not judged it yet; not in the app.

Sound break-ins, cause found (owner heard them even after the first fill, so that fix is withdrawn): every sentence fades to near-silence at its edges and the room noise was only laid outside the sentences (also in the app's build.py). Fix in the app, harness/product/social/bed.py: the background takes its colour from the quietest real moments of the voice itself and tops up to that level wherever the voice is quieter. Test clip: quietest moment -60 to -42 dB (hiss -37), moments more than 6 dB under the hiss 25 to 0, colour of the filler matches the hiss. Nothing in it is specific to one voice. Owner's ear pending.

Stored footage without a graphics card (16 frames, 2 passes, run twice): the second run reused the face points, both encoded pictures and the no-sound first answers (nothing made anew), and its faces equal the first run's (mean 0.001 of 255, largest 1). So the reuse works on the processor. The wall time (771 and 720 s) is not usable: other jobs ran alongside (decoding alone doubled). The saving for a second video stays an estimate, about 45 min on a 20 s video, and only for footage frames used before.

Stubble step unchanged on 4 other people (full dark beard, grey beard, long hair, short beard; 4 s each, 2 passes; harness/product/stubble.py, harness/eval/faces_stubble.py). Grain below the lip, filmed / drawn / with step: 2.19/1.77/2.26, 4.03/3.47/4.18, 1.28/1.19/1.40, 2.79/1.75/2.74; frame-to-frame change likewise back to the filmed level. No squiggles seen in the stills, microphones by the mouth unharmed (my eye; owner's pending). Short clips, one per person: weak.

OpenVINO second try, with the app's feed-forward-in-pieces kept in the converted model: peak 11.8 GB against the app's 3.5 GB, one call 67 s against 66 s (second try 95 s, other jobs ran alongside). Out: it cannot fit an 8 GB laptop. A Perplexity search found no published 2x for this model under 5 GB either; its suggestions (measure where the time goes, channels-last layout, real 8-bit math on the heaviest blocks) are next.

Owner on the four other faces: beards and microphones great, but mouths twitch when nobody speaks. Found: in quiet stretches the drawing holds the mouth open with teeth showing and jitters; the man with the heavy moustache is a second case (his mouth barely opens even while speaking). Trial harness/product/rest_mouth.py (no redraw: in quiet stretches of 0.24 s or more, the nearest well-closed drawn mouth of the same clip, eased over 4 pictures): long-haired woman, mouth opening in the quiet part 5.9 to 0.9 %, short beard 10.5 to 3.0 % (both numbers came from a too-short window; re-measured over all silent pictures: long hair 6.7 to 1.3 % over 25 pictures, short beard 9.9 to 3.3 % over 5 pictures, weak), grey beard unchanged by eye (the number is unreliable under the moustache). Does not help the moustache case. Owner's eye pending; not in the app.

Owner's product idea, not built: detect faulty moments automatically (mouth moving in silence, mouth not moving in speech, face lost) and let the edit cover them with a picture instead of redrawing.

Where one drawing call goes on the processor (harness/eval/profile_cpu_unet.py, one call, 63 s): convolutions 29 %, matrix multiplications 42 %, attention 17 %, copies 4 %, unpacking the 8-bit weights 2 %. No single cheap part to remove: a 2x needs every heavy operation faster, or fewer calls. Next: reuse the voice's effect from pass 1 in pass 2 (test rules in doc 104b).

Reusing the voice's effect from pass 1 in pass 2: measured before building (4 clips, 28 blocks, latent rows that are redrawn). Match between the two passes' effects 0.37 (0.14 to 0.60); even at the best scale 93 % of pass 2's effect is left unexplained. NEGATIVE, not built. (Measured on jobs without the example picture, see next line; the gap is far too large for that to change the answer, but it was not re-measured.)

Owner rejected 3 of the 4 other-people clips (mouth area twitches and shifts) and the second version was worse. Cause under test: my hand-made jobs left out the app's open-mouth example picture (ref_map), so the model saw the mouth of the very frame it was redrawing. Measured on the clips the owner saw (harness/eval/mouth_stability.py): the drawn mouth opening follows the FILMED one at 0.32 in the one clip the owner liked against 0.47, 0.62, 0.54 in the others; rest_mouth.py raised mouth jitter in 3 of 4 (worst 2.80 to 4.18). WITHDRAWN: the resting-mouth trial and my statement that it worked.

Four other faces redrawn with the app's open-mouth example picture (same clips, 2 passes). The drawn mouth follows the filmed one less: 0.33/0.47/0.62/0.54 to 0.15/0.18/0.44/0.36. NEW FAULT, seen in frame strips: the microphones in front of two mouths are rubbed out, because the model no longer sees the frame it redraws. The app uses that example picture, so any user with a mic, hair or a hand by the mouth has this fault today. Trial fix harness/product/occluders.py (MediaPipe selfie_multiclass, Apache-2.0, 16 MB, grown over same-colour neighbours; filmed pixels kept there): both mics back by eye; a mic buried in a dark beard at the side is not found. Owner's eye pending; not in the app.

WITHDRAWN: the mouth jitter numbers from harness/eval/mouth_stability.py (including 2.80 to 4.18 for the resting mouth). Two videos differing in 0.004 % of pixels score 2.65 and 3.20: the noise is as large as the differences reported. The copy and silent-opening numbers are also unreliable where a microphone covers the lower lip (grey beard clip). The measure cannot yet see the twitching the owner sees; the owner's eye judges.

Owner on before/now for three of the four faces: woman and short-beard man 'insanely better, I would post'; grey-bearded man (first in the video) still twitches at the mouth corners and near the nose. The keep-objects step is now in the app (lips.py calls occluders.py); on the owner's own footage it changes nothing (under 0.0001 % of pixels).

Flicker map (harness/eval/flicker_map.py: back-and-forth change, drawn minus filmed, lined up alike) puts the grey-bearded man's excess at the mouth corners and under the nose, matching the owner's description. Trial harness/product/steady.py (neighbour pictures moved along optical flow, averaged only where they nearly agree): excess lower on all four (1.64/0.62/0.81/1.61 to 1.21/0.43/0.51/1.18), fine detail 6 to 10 % lower, lip movement 2 to 7 % lower. The excess measure favours smoothing by construction, so this is no evidence that it looks better; owner's eye pending.

2 against 4 passes on the four faces (example picture, same clips): flicker excess 1.64/0.62/0.81/1.61 at 2 passes, 1.86/0.44/0.84/2.18 at 4. More passes did NOT make the drawing steadier by this measure (one of four better, two worse, one equal). The smoothing trial on the 2-pass faces gave 1.21/0.43/0.51/1.18, but the measure favours smoothing by construction; the owner's eye has not judged either.

Is the face finder swap of 27 December the cause of the twitching? No. harness/eval/finder_jitter.py on 34 clips (30 P40 windows and the four faces): back-and-forth movement of the mouth's place in the cut 1.60 with InsightFace, 1.54 with the free finder, shakier in 12 of 34. Places differ by 1.4 to 5 % of the eye distance. Next: the 30 P40 windows drawn with today's settings at 2 passes against the stored 20-pass runs (harness/eval/p40_now.py).

The owner's complaint of more twitching holds on a larger sample. 30 held-out P40 windows (6 people) drawn with today's settings at 2 passes against the stored 20-pass runs they were liked at: flicker 0.30 to 0.40 (+0.11, 95 % +0.05 to +0.18, worse in 19 of 30; the mean rose for all 6 people), detail 3.27 to 3.50. Cause not yet separated: passes, or another of today's changes (8-bit weights, 16-bit picture decoder, chin fix, window shift, one-time example, few-pass solver). Face placement by the free finder was already ruled out. Running: the same clips at 4 and at 20 passes with today's other settings.
- 2026-12-30: Passes are the cause of the added twitching. The same 30 clips of 6 people, today's settings, only the passes changed, against the stored 20-pass runs: 2 passes flicker 0.30 to 0.40 (95 % of the change +0.05 to +0.18), 4 passes 0.30 to 0.31 (-0.05 to +0.08). So the smaller weights, decoder and other savings are not to blame on average. The switch to 2 passes without a graphics card was made on 29 December from one clip judged by the owner: too small a sample. WITHDRAWN: "four passes are not steadier than two" (29 December, four clips). Those four new faces do twitch at 4 passes too, so harder faces are a second, open problem. The queued 20-pass run was stopped as no longer needed. Running: 3 passes, and clean-ups without AI on the 2-pass clips; note that the flicker measure favours smoothing by construction, so the owner's eye must judge those.

## Steady at the cost of 2 passes (rule written before the runs, 2026-12-30)
Goal set by the owner: no more computing than 2 passes cost today. Same 30 clips of 6 people, against the stored 20-pass runs.
- Arms: 3 passes (999, 500, 24); the same with the tiny picture decoder (`now3tiny_`); 2 passes with another second step, 999 + 300 (`now2low_`) and 999 + 700 (`now2high_`). The second step was never tuned; 500 was a first guess.
- An arm goes to the owner's eye if the flicker change's upper 95 % bound is at most +0.08 (what 4 passes reach) and detail is at least 3.1 (5 % under 20 passes). The owner's eye decides after that.
- Clean-ups without AI are reported with the same numbers but cannot pass on them: the flicker measure favours smoothing by construction.
- Tiny decoder on the processor, first timing with other jobs running: 1.3 s a frame against 18 to 21 s for the normal one in the same minute (normal one alone: 10.5 s in the long run).
- 2026-12-30: FAULT OF OURS, found and fixed. The chin fix of 29 December (hidden area 3 % lower, mask_low3.png) had a notch on each side at 60 % height; every drawing made with it at 512 px carries a small bright dot on each cheek, on all 6 people, at 2, 3 and 4 passes alike. Not in any run up to 28 December. Repaired mask (mask_low3b.png, 21 pixels differ): dots gone on all 6 at 2 and 4 passes. It was missed because the chin fix was checked on one face and only at the chin. New check for every change: harness/eval/whole_face.py. A second place, under the chin (the drawing's lower tip), is being checked in the finished picture.
- 2026-12-30: 3 passes (999, 500, 24) on the 30 clips: flicker 0.30 to 0.33 (95 % of the change -0.05 to +0.10), detail 3.46. Just misses the limit written beforehand (+0.08).
- 2026-12-30: Smoothing without AI (steady.py) on the 2-pass clips: flicker 0.40 to 0.22, detail 3.50 to 3.24 (20 passes: 0.30, 3.27); softening alone does little (0.39); all three clean-ups together 0.22 but detail 3.00. The measure favours smoothing by construction; blind pair against 4 passes being made from each person's most twitching clip. The test script now ignores faces the finder invents (it had picked a ghost face in some frames).
- 2026-12-30: Owner, order hidden, 2 passes + smoothing without AI against 4 passes, each of 6 people's most twitching 3 s clip: "literally no difference". They note that the footage was mostly not high quality, which makes judging harder; on the one good clip (the presenter) they saw none either. One rater, 6 clips, so "not told apart", not "equal". Smoothing is now in the app's paste step for drawings of 2 passes or fewer (LS_STEADY=0 turns it off), 0.15 s a picture on this laptop. Tried on a copy of a 317-frame 2-pass clip of the owner. Both arms of the pair also had the stubble step, which the app does not have yet. Next test: sharp full-size footage.
- 2026-12-30: Correction to the line on the pair test: the owner had noticed differences on this same footage in earlier rounds, so "no difference" counts for more than my remark about soft footage allowed.
- 2026-12-30: App. (1) It finds out by itself whether there is a graphics card (NVIDIA, 5.5 GB or more; TV_CARD_GB=0 pretends there is none), and the connector then says "about 4 hours" or "about 2 hours" instead of minutes. (2) Long drawings are saved block by block (product/progress.py): killed twice midway on the graphics card (once in the last pass, once while making the pictures) and started again, the result equals an uninterrupted run exactly (77 frames, largest difference 0). Not yet tried on the processor. (3) The stubble step is in the app. On the owner's clip it had printed creases of a filmed frown as thin lines on the drawn chin; it now leaves out whatever stands far above the skin's usual grain (grain filmed / drawn / before / now: owner 1.50/1.16/1.63/1.33, full beard 3.04/1.64/3.12/2.16).
- 2026-12-30: What smoothing does to sharpness, owner's clip, 80 frames: mouth 3.46 drawn, 3.28 smoothed (5 % less); filmed mouth 6.39. It runs on the drawn face before pasting, so nothing outside the pasted area passes through it; the rest of the picture has 21.0 against 21.3 in the footage, from saving the file again.
- 2026-12-30: Tiny picture decoder, colour repaired. On the owner's 17 s clip it alone made the lips pinker (lip colour 6.5 units off). Now 8 pictures per clip are made with both decoders, a straight-line colour correction is fitted on the mouth area and used on all: 1.2 off on pictures it was not fitted on. Then drawn on the owner and six other people: lips 0.9 to 2.2 off, back-and-forth change within 2 % of the normal decoder on all seven. My eye on stills: no difference; the owner's pending. On by default without a graphics card. A complete run without a card (voice included, nothing stored beforehand, started through run.py) follows.
- 2026-12-30: Memory fault found and repaired. A run without a graphics card with 17 s of face reached 9.8 GB in the drawing step (stopped by me): the whole clip was held several times over (film, three versions of each face, results), so memory grew with every second of face. Now only one 512 px copy of each face stays, everything else passes a few pictures at a time (product/few_frames.py). Pictures: 77 frames, normal picture maker, difference 0; 440 frames, tiny one, at most 1 step of 255. With a card, loading built the model full size first: ordinary memory 6.36 GB before, 2.42 GB now, difference 0. Pasting: 120 pictures, difference 0, 1.38 GB before and 1.14 GB now, and no longer growing with whole film frames. A run without a card with 6 s of face, all memory added up every second (eval/mem_watch.py), is under way.
- 2026-12-30: Owner on the photos: "Me likey with the photos", with a choice for the user. Photos stay on by default, chosen by the user's own AI program; "no photos" can be said (no_photos). In the video the owner saw I had picked them by hand; the automatic way has not yet made a video the owner judged.
- 2026-12-30: Night guard, first part (connector/night.py): the time worked is kept over restarts, the time left comes from the pieces drawn on that computer, a video that was cut off goes on when the AI program opens, only stops without progress count as a fault, and a laptop without its charger gives a message. Tested with made-up numbers only, not yet by killing a real run. Going on by itself after a restart, without opening anything, needs an entry in Windows' start-up list and is not built.
- 2026-12-30: Voice step without a card, memory. In the 6 s test it held 5.99 GB (all programs added up): 0.6 GB was the word checker's code waiting, and the voice program grew from about 4.4 to 5.3 GB over 32 takes. Now the checker loads when it is needed and the voice program starts afresh after every four takes and for each line. Two lines, 16 takes, restart per line only: 5.64 GB at most (0.4 GB of it an unneeded library load, since repaired; the whole step was not measured again after that repair and the restart every four takes). The 6 takes with the same text and seed as before are the same sample for sample. Of the 4.62 GB the voice program holds after one take, 1.89 GB is the model file and about 0.1 GB program files, which Windows can drop; its own memory is 2.61 GB. Hiding the graphics card, a shorter sound limit and the program's memory-saver setting change nothing. My guess that graphics card parts take memory there was wrong.
- 2026-12-30: The app's times for changing a line or redrawing a moment now follow the computer: without a card about 31 minutes for one line and 49 for 2 s of redrawn face (estimates from 17 minutes per second of face), before always "a few minutes".
- 2026-12-30: First complete video without a graphics card through the app's own runner, photos on (picked by hand by me), 34.2 s long, 6.2 s of face: 4826 s (80 min) from start to finished file. Voice 493 s, word times 27, graphics 140, mouth 4053, pasting 82, export 22. Mouth step inside: drawing 3147 s (22 pieces, 2 passes), encoding the footage 726, decoding 59, pasting back into the 512 px faces 94. Pessimistic: my memory tests ran beside it at lowest priority for about 20 minutes. Most memory at one moment, all programs added up: 5.99 GB (voice, before its repair), 4.91 during the mouth step (its program 4.83), others under 3.7. The mouth step's own memory without droppable files: 2.25 GB at one moment of the drawing, peak not measured. A laptop with 8 GB was not tried. The checker flags pauses of up to 1.44 s inside lines (light voice) and the length (34 s). Next: shorter pauses, encoding step (12 minutes for 6 s of face).
- 2026-12-30: Owner on the video made without a graphics card (34 s, 6 s of face, 80 min): "Id post it". One rater, one video. Asked for dials for the voice (excitement, speed) like paid services have; research running (doc 106).
- 2026-12-30: Long pauses inside a line are now shortened by themselves (product/social/pauses.py, before the word times are used): over 0.6 s becomes 0.5 s, both cut edges at the quietest spot, a loud stretch is left alone, own recordings are not touched. The light voice had stops of up to 1.44 s; videos the owner liked have about 0.5. Tried on copies of six videos, 17 pauses; the lines listened to again by the word checker (8 of 14 so far) still have every word right, likeness score within 0.04, longest pause 0.48 to 0.56 s. The owner has not heard it.
- 2026-12-30: Normal and light videos now use 2 passes and smoothing with a graphics card too (they had 4 and 3); "best" keeps 4. Reason: the owner's blind pairs of six people ("literally no difference"; one rater, six short clips) and their question whether the middle version could use it. Smoothing is not put on 4 passes: those flicker no more than 20 passes did (0.31 against 0.30) and smoothing costs about 5 % of the mouth's sharpness. Time saved on a whole video not measured yet.
