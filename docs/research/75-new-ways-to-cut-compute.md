# New ways to cut the compute of one video (28 December 2026)

Labels: **[M]** measured (by us, or by the source named), **[R]** read in a paper, code or page, **[C]** calculated, **[G]** guessed. "Snippet" = only seen in a search result. Nothing was run on the graphics card. Four small checks were done on the processor with files we already had; they are marked "new check".

## Answer in ten lines
1. The lip step is still the bill: at 4 passes it takes 221 of 287 seconds. Best lever: **redraw fewer seconds of face**. From 12.8 to 8 s saves 29 %, with no risk for the lips. [C]
2. **Draw every second mouth and rebuild the ones between.** Saves about 26 % with a safety share, 37 % without. Medium risk, above all in Spanish. New check: rebuilt mouths follow the drawn ones well (0.95 to 0.96). [M]
3. **Draw at 448 instead of 512 pixels.** Saves about 19 %. New check: our 720p footage has almost nothing that 448 would lose. How the network behaves at 448 is untested.
4. **Store per person what never changes**, including the first "no sound" answer of the network. Saves about 17 % from the second video on. Nearly no risk.
5. **Leave out the "no sound" run in the last pass only.** Saves about 7 %. One line of settings.
6. All percentages are of the 4-pass video (287 s). 4 passes passed the 28 clips (doc 73); the owner's eye is still open.
7. Together, realistic: **about 130 s of work instead of 408 s today (7 passes) or 287 s (4 passes)**, so 68 % and 55 % less. About 0.5 cents on an A4000, before starting costs. [C]
8. Lower bound if everything works: about 95 to 105 s and 0.4 cents. Below that the voice (38 s) is the biggest part.
9. A rule worth copying from a December 2026 paper: **every trick must beat "simply one pass fewer" at the same cost.** Many tricks fail that. [R]
10. No new open lip model is ready to replace ours. Skipping silent moments, a mouth library and the lip step in the browser are not worth it.

## 1. Where the seconds go
26 s video, 12.8 s with the face, 326 drawn frames, laptop when cool.

| Part | 7 passes | 4 passes | Source |
|---|---|---|---|
| Network | 283 | 162 | 149 or 85 calls x 1.9 s [M/C] |
| Picture decoder | 44 | 44 | the 59 s of coding, split like the log of `soc_v12_all` [C] |
| Picture encoder | 15 | 15 | same |
| Voice, four takes | 38 | 38 | [M] |
| Small steps (14 of them finding the face) | 28 | 28 | [M] |
| **Sum** | **408** | **287** | |

- One call = 16 frames, done twice: once with the sound, once without. So 4 passes = 8 runs per block.
- Captions, pictures and export (about 100 s) use the processor and are not in this sum.
- On the warm laptop everything is slower: the real video took 797 s, one call about 3.5 s (527 s for 149).

### New checks on the processor [M]
| Question | Result | Meaning |
|---|---|---|
| How much of the face time is silence? (23 face clips, 6,275 frames, some made from the same sound) | 9.8 % quiet; 4.1 % after leaving 2 frames beside speech; only 1.4 % in stretches of a whole block | Skipping silence saves at most 4 %. **Closed** |
| Can every second mouth be rebuilt from its neighbours? (3 videos, 1,208 drawn frames, owner, English, simple optical flow) | Lip opening follows at 0.95 to 0.96; detail 97 %; closed frames still closed in 85 %; 5 % of frames clearly wrong (over 0.05 of the mouth width) | Good enough to test |
| Same, per block of 16 | 27 of 74 blocks hold at least one clearly wrong frame, 8 of 74 a very wrong one | A safety share of about 30 % makes sense |
| What does a smaller drawing lose? (10 frames, detail against the footage after resizing and the picture coder) | 512: 0.92, **448: 0.90**, 384: 0.78, 320: 0.73. Today's finished drawing: 0.50 | 448 costs nothing visible; 384 does |
| Can the liveliest of four takes be told early? (32 groups of four) | After half the take, keeping the best two: pitch span 7.5 against 7.8 semitones, 25 % less speech. Keeping one: 7.05 | Small gain |

Limits: one person, one voice, English. The "truth" in the second check is our own drawing, not a real mouth.
Scripts: `interp.py`, `size.py`, `scene.py`, `early.py`, `ops.py` in the session scratchpad.

## 2. All ideas, ranked
Saving = seconds and share of the 4-pass video (287 s), each idea alone. All savings are [C]. At 7 passes the network ideas save more seconds.

| # | Idea | Saving | Lip risk | Effort | New? |
|---|---|---|---|---|---|
| **1** | Redraw 8 s of face instead of 12.8 | 83 s, **29 %** | none | 3 h, plus 2 min of filming | the untouched-footage part is new |
| **2** | Every second mouth, full rate where lips move fast | 75 s, **26 %** (107 s, 37 % with no safety share) | medium, high in Spanish | 6 h | new form of an old test |
| **3** | Draw at 448 pixels | 55 s, **19 %** | low to medium | 2 h | yes |
| **4** | Store per person: face positions, encoded frames, first no-sound answer | 29 + 19 s, **17 %** | almost none | 5 h | the last part is new |
| **5** | No "no sound" run in the last pass | 20 s, **7 %** | low | 0.5 h | not tested alone |
| 6 | Redraw only what changed after an edit | 61 % of the lip step of each redo | low | 4 h | yes |
| 7 | Sign-off of 2 s, drawn once, reused in every video | 34 s, 12 % | none | 1 h | yes |
| 8 | Small round face drawn at 320 pixels (if 5 of 12.8 s are shown small) | 54 s, 19 % | low at that size | 3 h | yes |
| 9 | Compile the network (doc 74) | about 48 s, 17 % | very low | 4 to 8 h | no, still open |
| 10 | First two passes at half frame rate, last two at full | 40 s, 14 % | medium | 5 h | yes, fallback for 2 |
| 11 | Crop with borrowed brightness statistics | 33 s, 11 % | medium to high | 8 h | repairs the failed crop |
| 12 | Show a draft without lips first | 221 s for every version thrown away | none | 2 h | yes |
| 13 | Drop two of four voice takes at half length | 8 s, 3 % | none | 3 h | yes |
| 14 | Move still pictures without the browser engine; encode on the card or in the user's browser | 0 card seconds; perhaps 40 of 100 processor seconds [G] | none | 4 h | partly |
| 15 | Share the identical start of both runs; replace the silent sound layer by a constant | 5 s, 2 % | none, same numbers | 4 h | yes, small |

**How each works, evidence, licence, smallest test (numbers 6 to 15; the top five follow in section 3)**

- **6 Redraw after an edit.** Today a reworded line deletes the whole face clip, because all parts are drawn as one take. Keep the old drawings and redraw only the changed line plus one block on each side: for 94 changed frames, 126 of 326. HeyGen documents the same idea (34 % of frames in its example, `lit/J2`). Own code. *Test:* reword one line of a finished video. Pass: untouched frames identical, no jump at the joins, lip step under half.
- **7 Fixed sign-off.** The same closing sentence, voice and lips are stored as a finished piece. Own code. *Test:* use one stored ending in two videos; the owner must not find it odd. Weakness: viewers of several posts see the same take, and calls to act did not help views (doc 69).
- **8 Small face.** A face at 40 % size needs fewer drawn pixels. 320 pixels is 36 % of the network work by operation count. No study of lip errors against face size was found. *Test:* one clip at 512 and at 320, both shown in the circle, 10 blind pairs. Pass: 320 not picked as worse more than 7 times. In our split shots the face has full width, so this only counts for a new round-face format.
- **9 Compile.** See doc 74: 200 to 100 ms per network run in LatentSync pull request 295 (card not named) [R]. The 30 % used here is a cautious guess. Free licence (PyTorch, Triton). *Test:* 20 calls each way after warm-up. Pass: at least 20 % faster on the warm laptop, outputs equal up to rounding.
- **10 Half rate only at first.** Early passes fix coarse things that change slowly, so they see every second frame; the last passes see all frames and their own sounds. TPDiff reports 1.5 times faster, but it **trained** its model for this [R]. *Test:* four practice clips against 3 full passes, which cost the same. Pass: better than those on LSE-C and opening.
- **11 Better crop.** Our crop failed because skin colour shifted (P51); the suspected cause is that the network averages over the whole picture. DistriFusion had this problem with picture pieces and corrects the averages with those of the previous pass, close to exact in its pictures [R]. But it needs warm-up passes and says very few passes "may not work". *Test:* two clips, skin colour within 1 of 255. Stop there if it fails.
- **12 Draft first.** The user sees voice, captions and pictures over the untouched face, marked "lips not drawn yet", and pays for the lips only after saying yes. Saves nothing for people who accept the first version. *Test:* none on the card; count how often a version is thrown away.
- **13 Voice.** The idea of stopping weak candidates early is known for text (Speculative Rejection) [snippet]; none was found for speech. *Test:* done above on old takes. Next: one video, and the owner's ear.
- **14 Export.** 515 of 654 frames are drawn by Chrome because photos move slowly all the time [M]. Moving photos in ffmpeg and letting Chrome draw only text would cut most of that. ffmpeg's licence depends on the build. *Test:* one video, picture compared by eye, time halved.
- **15 Exact sharing.** Before the first sound layer both runs are identical: 3.7 % of one run. With silence as sound, that layer gives a constant (2.6 %) [C, counted from the network plan]. *Test:* output equal up to rounding.

**One free side effect:** slower speech costs compute. The same script at 87 % speed needed 170 calls instead of 149 (+14 %) [M].

## 3. The top five in detail

### 1. Redraw fewer seconds
**How.** The hook shows the redrawn face for 3 to 4 s, then the voice runs on over pictures and over **real, untouched** footage in which the mouth is not speaking or not visible: listening, nodding, walking, hands, from behind, or a close crop of eyes and brows. The last sentence shows the redrawn face again.

**Saving.** 4.8 / 12.8 of (162 + 44 + 15) = 83 s. Each second of face not redrawn saves 17 s of card time.

**Evidence.**
- Emplifi, brand Reels on Facebook, March 2026: a person in the first 3 s goes with +10.1 % still watching at 10 s, but -2.4 % at 30 s. Speech early: +24.7 % and +6.6 % [R, correlation; sample size not on the page].
- Field experiment, 12,468 online learners: a face shown only part of the time gave the same drop-out and the same learning, but felt more tiring [R]. Lessons, not social videos.
- Sync Labs offers this as a product feature: shots where "the speaker is off camera" or "the listener is on screen" keep their original picture, and these seconds are not billed [R].
- Film sound editors do the same with actors turned away from the camera ("cheating a line") [snippet].
- **No good study on the best share of face in short videos was found.** Vendor numbers (30 to 40 % longer watching) have no method behind them.

**Licence:** own footage. **Risk:** none for lips; taste and trust.

**Smallest test.** No graphics card. Remake one finished video with the same sound: 8 s redrawn face, the rest eye crops and existing silent moments. Blind, side by side, owner plus two people. **Pass:** at least two of three would post the new one or see no difference. Then ask the owner for two minutes of silent footage. Real proof comes from posts (skip rate, watch time).

**Why it might fail.** The owner's face is the selling point, and half face was their own choice. Eye crops may look strange. Silent shots repeat quickly if the library is small. The present footage is mostly speech, so the good version needs filming.

### 2. Every second mouth
**How.** The network draws only every second frame. The mouth between is bent and mixed from its two neighbours, inside the straightened face, and pasted onto the **real** frame, so eyes and head keep all 25 frames. Blocks with fast speech or many B/P/M closures are drawn in full.

**Saving.** With 30 % of the frames in full-rate blocks, 65 % of all frames are drawn: 35 % of 221 s = 77, minus about 2 s for rebuilding = 75 s.

**Evidence.**
- Our own test (doc 07), LatentSync 1.5, five sentences per language: English LSE-C 7.27 to **7.56**, closure 0.41 to 0.43; Spanish 6.35 to **5.88** [M]. It was dropped for Spanish, not for English.
- That test bent the whole picture. Eye sharpness fell from 0.87 to 0.76. Rebuilding only the mouth avoids this.
- New check above: 0.95 to 0.96, 85 % of closures kept.
- Hearing study with faces at 12.5 against 25 pictures a second: no reliable difference for the group; 8.3 was clearly worse (Vitkovitch and Barber 1994) [abstract seen in an index]. It tested understanding speech, not whether a mouth looks real.
- No paper was found that tests half rate plus rebuilding for a redrawn mouth.

**Licence:** optical flow in OpenCV is free; RIFE 4.26 is MIT for code and models [R]. RIFE speed on our card: not found.

**Smallest test.** The four practice clips and two Spanish ones, same seed. Arms: (a) 4 passes, all frames; (b) 4 passes, half rate; (c) **2 passes, all frames, the same cost as b**. The setting `half` exists; it must be made to work with moving block borders and mouth-only rebuilding. **Pass:** b within the P54 limits against a (opening 0.01, closed share 0.03, LSE-C 0.3, detail 0.05, boil 0.10) and better than c. English and Spanish are judged separately. Then 28 clips and the owner's eye.

**Why it might fail.** At half rate the motion layers see movements twice as fast as in training. A closure of one frame is lost for good (2 of 121 here, both missed). Smooth in-between mouths may look mushy, and the sync score would not notice. In Spanish it has already failed once.

### 3. Draw at 448 pixels
**How.** The straightened face is 420 x 560 pixels and is stretched to 512 x 512 for the network, about 1.4 times wider than our 720p footage really is. At 448 it is still about 1.25 times wider and 6 % lower than the footage.

**Saving.** Network work 74.6 % (operations counted), picture coding 76.6 %: 41 + 14 = 55 s. Memory falls as well.

**Evidence.** The new check: 0.90 instead of 0.92 of the detail survives, while the finished drawing keeps only 0.50. For plain SD 1.5 a 2026 paper gives FID 38.4 at 512 x 512, 39.8 at 400 x 560 and 38.8 at 480 x 360 (lower is better), so little change; a taste score fell from 0.24 to about -0.05 [R, table read by machine, row order as I understand it]. Newer SDXL breaks down badly in the same table. **No test of LatentSync at 448 was found.**

**Licence:** nothing new. **Risk:** the network was trained on 512 only.

**Smallest test.** Four practice clips, 4 passes at 448 against 4 passes at 512 and against **3 passes at 512, which cost the same network time**. **Pass:** P54 limits, skin colour within 1.5 of 255, and not worse than 3 passes. About 20 minutes of card time.

**Why it might fail.** The crop test showed how sensitive the network is to a changed picture. Teeth are few pixels, and fewer latent points may blur them. Footage in 1080p loses more than ours. And 3 passes may simply be as good.

### 4. Store per person what never changes
**How.** Three things depend only on the footage, not on the words: (a) face positions, (b) the encoded frames, (c) **the network's first answer without sound**. For (c): every video starts from the same noise (same seed, same noise for every frame), so the first no-sound run on a given piece of footage is always the same calculation. It can be saved and loaded.

**Saving.** (a) 14 s, (b) 15 s, (c) one of 8 runs, less one block that does not fit the grid: 19 s. Together 48 s. Nothing for a person's first video; that one fills the store at no extra cost.

**Evidence.** (a) and (b) are planned in `lit/K2` but not built for this program. (c): read from the program code; not found in any paper. A related method, NIRVANA (NSDI 2024), reuses half-finished pictures between users and saves 21 % of card time [R]; ours would be exact instead of similar. HeyGen stores its reference inputs after the first pass [R].

**Licence:** own code. **Size:** 32 kB per frame and kind [C], under 150 MB for our 45 s of footage.

**What must change.** Footage pieces must start on multiples of 16 frames. The example frame for each picture must be fixed per person, not chosen per video. The encoder adds a tiny random part, which gets frozen.

**Smallest test.** Draw one short clip twice, normal and from the store, same grid and examples. **Pass:** mean difference below 1 of 255 in the mouth, as in P65. Then compare fixed with chosen example frames on the practice clips.

**Why it might fail.** Many users of a free app may make only one video. A new recording empties the store. Stored faces are personal data and need consent and a deletion date. The fixed grid limits the choice of calm footage by up to 8 frames.

### 5. Last pass without the "no sound" run
**How.** In the last pass only the run that hears the sound is made. The other runs already pushed the lips towards the sound.

**Saving.** One of 8 runs: 20 s. With idea 4 the runs fall from 8 to 6.

**Evidence.** In the 4-pass plan (999, 645, 343, 24) the leftover noise is 0.15 of the picture in the last pass, against 0.96 in the pass before [C]. So the same difference moves the picture about 6 times less. "Adaptive Guidance" found the second run largely redundant in late passes and saved about 25 % [abstract read].

**Be careful: this family failed here.** Leaving out guidance in half of the passes lost 0.7 to 0.9 LSE-C (P49). There the skipped passes included ones with much more noise (step 401 and below). The very last pass alone was never tested.

**Smallest test.** Setting `"cfg_win": [100, 999]`, four practice clips. **Pass:** LSE-C at most 0.1 lower, opening at most 0.005 lower. Tighter than P54, because the gain is small. No second try.

**Why it might fail.** With so few passes the last one does more work than in a 10-pass plan. The gain is small enough to be eaten by one other loss.

## 4. All together
Calculated with the same sums. Savings overlap, so they were multiplied through, not added. Cents: A4000 at $0.15 an hour, speed 1.02, formula of doc 74, **without** starting, waiting and storage.

| Package | Card work | Against 7 / 4 passes | Cents |
|---|---|---|---|
| Today, 7 passes | 408 s | | 1.7 |
| 4 passes | 287 s | -30 % / 0 | 1.2 |
| + store per person (4) | 238 s | -42 % / -17 % | 1.0 |
| + 8 s of face (1) | 168 s | -59 % / -41 % | 0.7 |
| **+ last pass (5) and 448 pixels (3): realistic** | **130 s** | **-68 % / -55 %** | **0.5** |
| + every second mouth (2) | 104 s | -74 % / -64 % | 0.4 |
| + compiling (30 % guessed) | 93 s | -77 % / -67 % | 0.4 |
| Same as "realistic" but with 12.8 s of face | 177 s | -57 % / -38 % | 0.7 |

- **Realistic lower bound: about 130 s and 0.5 cents.** I would bet on 130 to 170 s [G].
- A person's first video needs about 40 s more.
- **The full bill falls less.** Doc 74 has about 1.3 cents of starting and fixed cost per video at 10 a day and 0.5 at 100 a day. So about 1.8 and 1.0 cents instead of 2.5 and 1.7.
- **Waiting on the laptop:** 797 s today. For 130 s of work I expect about 5 to 6 minutes [G]; shorter runs also mean fewer heat pauses.
- **Quality losses add up too.** 4 passes, 448 pixels and the last pass each take a little. The package must be judged as a whole against 7 passes.
- **What remains:** voice 38 s, small steps 14 s, export 100 s on the processor. Then the voice is the next target.

**Order for the main session:** 5 and 3 in one evening (settings and a small change), then 4 (exact, safe), then 1 by editing only, then 2. Use 3 full passes as the control everywhere.

## 5. The other angles in short
**Rule from StudentProbe** (arXiv 2612.10628, December 2026) [R]. On few-pass video models the authors compared tricks with "one pass fewer" at equal time. Frame skipping inside the network, sparse attention and ready-made caches lost. A lighter picture decoder and compiling were worth it. Guidance tricks were not tested, and all models were of another type. For us it closes DeepCache, block caches and frame interleaving (FIS-DiT, 2.1 to 2.4 times on its own numbers) at 4 passes.

**Starting later from something that exists.** Tested in P34 to P36: a draft start copied less of the old mouth but lost fine detail (0.69 against 0.85). A start from the real frame would show the old mouth. At 4 passes there is only one pass to win. Closed.

**Mouth library, retrieval, reuse of syllables.** P5 to P7: real mouths were crisper but twitched and shifted. Lines repeat too rarely; only whole fixed sentences (idea 7) make sense.

**Lip step in the browser: still no.** New number: the small `talkinghead` model needs 36.5 ms a frame as a program and 245 ms in Chrome on the same M4 Pro, 6.7 times slower [R]. Ours is far heavier.

**Other open lip models**

| Model | State on 28 December 2026 | Verdict |
|---|---|---|
| talkinghead (Ampixa, November 2026) | Apache-2.0, 169 MB, 1.2 GB on the card, about 40 ms a frame on an RTX 3050 Ti laptop. Lip score 7.94 for a newer, unreleased part, against 9.97 for LatentSync (12 clips). Only English and Nepali. Dubbing a video: "experimental, not ready for use yet" [R] | Too weak now. **Look again in two months**; could draw drafts |
| Lip Forcing 1.3B | "Coming soon"; only the 14B version is out, 37 GB [R] | Wait |
| VidDub, 2 passes | Weights out; companies and web apps need written permission; keeps the person less well than LatentSync (`lit/K1`) | No |
| TBDub, X-Dub | 15 GB and more (`lit/K1`); public X-Dub is built on a 5B model [snippet] | No |
| 6.6-million-number student (arXiv 2612.18661) | 13 times real time, code out, but trained per character on hours of video; licence of the code not stated [R] | Needs training |

**What companies document.** HeyGen: 24 passes without a second run, stored references, compiled code 3 times faster than plain; no number formats mentioned [R]. Sync Labs: unredrawn seconds are free [R]. Both do what ideas 1, 4 and 9 say.

**Voice.** A smaller 0.6B version of our voice model exists. Not proposed: the owner chose the present voice by ear, and the whole voice step is 38 s.

**Other fields.** Animation "on twos" and video phones led to idea 2, video codecs (send only what changed) to 6, film dubbing to 1, multi-card picture making to 11.

## 6. Already done or closed (not proposed again)
| Topic | Outcome | Where |
|---|---|---|
| 20 to 10 to 7 passes, better plan | taken | docs 54, 57, 59, 63 |
| 4 passes | inside all limits on 28 clips; owner's eye open | doc 73 |
| 3 passes | inside limits on 4 clips, everything slightly worse | doc 73 |
| LCM add-on | gives nothing | doc 73 |
| 8-bit file; 4-bit | taken for memory; 4-bit fails | docs 57, 59 |
| Guidance off, early only, middle only | lips lose the sound | doc 57 (P49) |
| Smaller crop | skin colour and stuck lips | doc 57 (P51) |
| Fewer frames per block | sync worse | doc 07 |
| Half frame rate | English fine, Spanish worse (1.5, five sentences each) | doc 07 |
| TAESD, token merging, TeaCache | closed on paper; I found no test of our own | `lit/K1`, `lit/K2` |
| Unpacking once, cudnn.benchmark, both runs at once | under 5 to 6 % | doc 65 (P61) |
| Heat timetables | none faster | doc 66 (P63, P64) |
| Only frames on screen, one take, each example encoded once | taken | docs 65, 66 |
| Draft start, draft for the lips only | no gain | docs 42 to 44 |
| Voice kept loaded | taken, 231 to 44 s | doc 65 |
| Cards, providers, compiling, TensorRT | read and calculated | doc 74 |

## 7. Not found, and what could make this wrong
- Any test of LatentSync 1.6 at 448 pixels, at half rate with mouth-only rebuilding, or with a stored no-sound answer.
- A sound study on how much face a short video needs. Idea 1 rests on judgement.
- A study on how small a face must be before lip errors disappear.
- Speed of RIFE on our card; the licence of the 6.6M student.
- The split between encoder and decoder comes from one warm run.
- All seconds are for one laptop, one person and one video. Small steps are assumed not to shrink with less face.
- My processor checks used three videos of one person.
- Several pages were read through a summarising tool; look at exact table cells again before quoting them.

## Sources
**Read (28 December 2026):** arxiv.org/html/2612.10628 (StudentProbe; most of it) · arxiv.org/html/2605.11869 (FIS-DiT) · ar5iv.labs.arxiv.org/html/2402.19481 (DistriFusion) · ar5iv.labs.arxiv.org/html/2312.04429 (NIRVANA) · arxiv.org/html/2410.19355v2 (FasterCache) · arxiv.org/pdf/2604.05524 (picture sizes, tables 1 and 2) · arxiv.org/abs/2312.12487 (Adaptive Guidance, abstract) · arxiv.org/abs/2612.18661 (small student, abstract) · github.com/cvlab-kaist/LipForcing · github.com/Ampixa/talkinghead · huggingface.co/ampixa/talkinghead · xiaohu.ai/en/article/ampixa-talkinghead · github.com/hzwer/Practical-RIFE · heygen.com/research/avatar-v-inference · sync.so/docs/developer-guides/segments · emplifi.io/resources/facebook-reels-data · vhil.stanford.edu (Kizilcec, Bailenson and Gomez 2015, abstract)

**Search results only:** TPDiff (arxiv.org/abs/2503.09566) · Vitkovitch and Barber 1994 (journal index, acnpsearch.unibo.it) · Speculative Rejection (arxiv.org/html/2410.20290v1) · "cheating a line" (taylorfrancis.com, chapter on ADR) · X-Dub (github.com/KlingAIResearch/X-Dub) · vendor claims on cutaways (clip-forge.io, clipspeed.ai)

**Our own files:** docs 07, 42 to 44, 54, 57, 59, 63, 65, 66, 69, 73, 74; `lit/K1`, `lit/K2`, `lit/J2_how_the_companies_do_it`, `lit/E2`; `harness/eval/profile_latentsync.py`, `harness/product/social/`; LatentSync 1.6 code (`lipsync_pipeline.py`, `stage2_512.yaml`); run log `profile_v2.csv`.
