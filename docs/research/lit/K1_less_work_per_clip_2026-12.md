# K1. Less work per clip: ways to cut LatentSync 1.6 compute that we have not tried

Written 2026-12-25. Reading and arithmetic only. No clip was made, no graphics card job was run, no model was downloaded.

**How to read the labels**
- **[opened]** I opened the page or file myself. Web pages were read through a summarising tool, so exact table cells should be looked at again before they are quoted in a paper.
- **[snippet]** I only saw it in a search result.
- **[ours]** read from our own code, our run log, or a calculation done on the processor.
- **[guess]** my own reasoning. Not tested by anyone I found.

## 1. Short answer

Four changes look worth testing. All can be done in our own runner, with no new model and no training.

1. **Better pass plan.** Our 10 passes start at the wrong noise level, and the last pass does almost nothing. Fix that and use a solver that remembers earlier passes. Aim: 7 or 8 passes.
2. **Stop computing the top quarter of the face picture.** It is always thrown away.
3. **Reuse the push towards the sound** instead of switching it off in some passes. Same saving as P49, safer in theory.
4. **Tidier 16-frame blocks.** For a 3 s clip, 7 of 57 block runs are avoidable.

Realistic total if two or three survive the lip checks: **236 s down to about 140 to 165 s** for the 3 s clip. That is a guess built from arithmetic, not a measurement.

No ready-made few-step model that fits 6 GB as released was found. VidDub is the nearest one.

## 2. Where our 236 s go

From `runs/profile_v2.csv`, the four P46 practice clips with 10 passes [ours]:

| Part | Seconds | Note |
|---|---|---|
| Main network | 140 to 192, mean 174 | 57 block runs, each done twice (with and without sound) = 114 runs, about 1.5 s each |
| Picture encoding | 10 | the same for every clip made from the same footage |
| Picture decoding | 10 to 21 | same work each time, yet the time doubles in some runs |
| Pasting | 6 to 30 | on the processor |
| Rest (saving, two video encodes, files) | 13 to 19 | includes a compressed save of the raw faces |

**Warning for every speed test.** The same 57 block runs took between 140 and 225 s in the wider P46 log. Heat or other programs are the likely cause [guess]. A saving under about 20 % cannot be seen in one timing. Count network runs first, and time old and new in alternation.

**What the network spends its work on.** I counted operations on the processor with an empty copy of the network (no weights) [ours]:

| Part | Share of operations |
|---|---|
| Motion layers | 27 % |
| Spatial attention blocks | 34 % |
| of which attention across the picture at full size | 11 % |
| Attention to the sound | 2 % |
| Convolution blocks | 31 % |

Operations are not seconds. On this card the true shares may differ.

## 3. Three things found in our own setup

### 3a. The pass plan wastes a pass and starts in the wrong place
`configs/scheduler_config.json` does not set `timestep_spacing`, so diffusers uses "leading". I printed the plan [ours]:

| Passes | Noise steps used | First step | Last step |
|---|---|---|---|
| 20 | 951, 901 ... 51, 1 | 951 | 1 |
| 10 | 901, 801 ... 101, 1 | 901 | 1 |
| 5 | 801, 601, 401, 201, 1 | 801 | 1 |

- **The last pass is almost empty.** At step 1 the noise level is 0.041 and it goes to 0.029. The picture can change by about 1 %. It costs a full pass, 10 % of the network time.
- **The first pass is told the wrong thing.** The input is pure noise, but the model is told it is at step 901. The fewer the passes, the bigger the error.
- Lin et al. describe both flaws and recommend "trailing" spacing (999, 899 ... 99). They show it is clearly better at 5 steps and only slightly at 25. They give no score for this part, only pictures [opened: S1].
- Our earlier 5-pass results on version 1.5 used this same weak plan (the scheduler file in both folders is identical). They may understate what few passes can do [guess].

### 3b. The top of the picture is computed and thrown away
The repainted area (`latentsync/utils/mask.png`) covers rows 24 to 60 of the 64 rows the network works on [ours]. Rows 0 to 23 are replaced by the original in `paste_surrounding_pixels_back`. They only serve as context.

Work left when the network sees fewer rows [ours, operation count]:

| Rows x columns | Share of work |
|---|---|
| 64 x 64 (now) | 100 % |
| 56 x 64 | 86 % |
| **48 x 64 (rows 16 to 63)** | **73 %** |
| 40 x 64 | 60 % (would cut into the safety margin) |

### 3c. Moving block borders cost extra blocks
Borders move by 0, 8, 4, 12 frames. Short pieces at the ends still run as full 16-frame blocks and the surplus is dropped (`windows()` and `_fwd` in `profile_latentsync.py`) [ours].

| Clip | Block runs in 10 passes | Lowest possible | Avoidable |
|---|---|---|---|
| 77 frames (the logged 3 s clips fit this) | 57 | 50 | 12 % |
| 125 frames (5 s) | 87 | 80 | 8 % |
| 200 frames (8 s) | 132 | 130 | 1.5 % |

**This matters for DeepCache (P50) too.** Block contents change from pass to pass, so inner results must be stored per frame of the clip, not per block. Otherwise frames get their neighbours' features. The other option is to keep the same border for two passes in a row.

## 4. Candidates worth a test

Savings are against 236 s (174 s network, 62 s rest). They overlap and must not be added up.

### 4.1 Better pass plan and solver, 7 or 8 passes
- **What:** choose better noise steps, and use the previous pass to predict the next one better.
- **Evidence:**
  - DPM-Solver++ (2M) reached in 15 to 20 steps the error the common 50-step method has, on Stable Diffusion at guidance 7.5 [opened: S2]. Our guidance is 1.5, which should be easier [guess].
  - NVIDIA's "Align Your Steps" gives a tuned 10-step list for SD 1.5: 999, 850, 736, 645, 545, 455, 343, 233, 124, 24, 0 [opened: S3]. On ImageNet with 10 network calls, the score (FID, lower is better) went from 4.82 to 4.31 with DPM-Solver++ (2M) [opened: S4]. For video (SVD, 10 steps) 58 % preferred it over 42 % [opened: S4].
  - A LatentSync user reports 12 and 8 passes "stayed close" and 4 drifted most. Private clip, no numbers, solver not named [opened: S5].
- **Contradiction:** one blog found little difference between such lists [snippet]. Nobody I found tested them on an inpainting or lip-sync model.
- **Code and licence:** already in our diffusers 0.32.2. `DPMSolverMultistepScheduler.set_timesteps` accepts a custom list [ours].
- **Change:** the scheduler line in the runner. Our patches sit on `DDIMScheduler.step` and `set_timesteps`, so they must be moved. The solver gets the whole clip each pass, so moving borders do not disturb its memory.
- **Saving:** 8 passes: 174 x 0.2 = **35 s**. 7 passes: 174 x 0.3 = **52 s**. Only dropping the last pass: **17 s**.
- **Risk:** low to medium. Finest texture is made in the last useful passes. Watch teeth and beard.
- **Effort:** 2 to 4 hours.
- **Test:** same seed, four practice clips. Arms: (a) today's 10; (b) today's plan without the last pass; (c) trailing DDIM 8; (d) DPM-Solver++ 8 trailing; (e) DPM-Solver++ 7 with the NVIDIA list resampled. Compare each with the 40-pass picture around the mouth, then use the P49 limits.

### 4.2 Compute only the lower three quarters of the face picture
- **What:** after the first two passes, hand the network rows 16 to 63 only.
- **Evidence that skipping untouched areas can work:**
  - SIGE: Stable Diffusion single pass 369 ms to 95 ms with about 11.5 % of the picture edited, RTX 3090. It reuses stored statistics for the normalising layers, because the untouched part influences them [opened: S6].
  - RegionE: 2.1 to 2.6 times faster, PSNR 30.5 to 32.1, on large transformer image editors, H800. It runs full passes first and last to avoid seams [opened: S7].
  - LightningCP: made for talking heads with this kind of network. Limiting attention to the face adds only about 9 % less work. Most of its 3 times gain comes from caching and from using several graphics cards [opened: S8].
- **Our case is easier and smaller.** We edit about 40 % of the picture, so SIGE-size gains are out of reach. But a plain rectangular crop needs no special code.
- **Code and licence:** SIGE has code; GitHub shows no standard licence. RegionE's repository shows no licence. We need neither.
- **Change:** `_fwd_block` in the runner: cut `sample[..., 16:, :]`, run, fill the top rows of the answer with anything. Picture decoding can be cut the same way.
- **Saving:** 27 % less work in 8 of 10 passes = 22 % of 174 = **38 s** by operation count. Expect 25 to 40 s. Working memory also falls.
- **Risk:** medium. `InflatedGroupNorm` in `resnet.py` averages over the whole picture of each frame. Without the bright forehead, skin tone may shift. The model was trained on whole aligned faces. Both are visible in stills.
- **Effort:** 3 to 5 hours.
- **Test:** crop from pass 1, from pass 3, and never. Check first: average skin colour inside the mask against no crop, and the seam at the nose. Stop there if colour moves visibly.

### 4.3 Reuse the push towards the sound
- **What:** in some passes run only the branch that hears the sound, and add the stored difference from the last full pass.
- **Not the same as P49.** P49 drops guidance in those passes. This keeps an older copy of it. The cost is the same.
- **Evidence:** FasterCache does this with separate handling of coarse and fine detail. In its test the picture stayed closer to the original with that handling than without (PSNR 28.41 against 27.97). The whole method gave 1.54 to 1.68 times on video transformers with 30 to 150 steps on an A100 [opened: S9].
- **Warnings:** no test on our network type and none under 30 steps. A 2026 paper says FasterCache brings visible faults on another model [snippet]. "Adaptive Guidance" finds the late passes hardly need guidance and saves about 25 % by dropping it there. It says its reuse variant for early passes drifts from the original [opened, abstract only: S10].
- **Why it may suit us:** at guidance 1.5 only half of the difference is added, so an old copy does half the harm. The stored data is tiny and kept per frame, so moving borders are no problem [guess].
- **Code and licence:** FasterCache's repository shows no licence. About 10 lines of our own are enough.
- **Change:** next to `cfg_win` in `_fwd_block`. The difference must be stored for the whole clip in `_fwd`.
- **Saving:** reuse in 5 of 10 passes removes one quarter of the network work = **43 s**. 6 of 10 passes = **52 s**. This replaces P49's saving, it does not add to it.
- **Risk:** low to medium. Lips may open a little less or late, because the difference carries the sound.
- **Effort:** 2 hours.
- **Test:** add one arm to P49: full guidance in passes 1, 2, 3, 5 and 7, reuse in the others. Same limits as P49. Lip opening and sync decide.

### 4.4 Tidier blocks
- **What:** pick border positions, or a clip length, that need no extra blocks.
- **Evidence:** our own count (3c). No paper needed.
- **Change:** the offsets in `windows()`.
- **Saving:** 3 s clip 7 of 57 = **21 s**. 5 s clip 8 %. 8 s clip nothing useful.
- **Catch:** for 77 and 125 frames the free offsets are 0, 13, 14 and 15. They sit within three frames of each other, so borders are hidden less well and flicker may return. The better way is a clip length with 8 frames of slack, such as 72, 120, 136, 184 or 200 frames. Then offsets 0 and 8 to 15 are all free.
- **Risk:** none for teeth. Some for flicker.
- **Effort:** 1 hour.
- **Test:** 120 frames with offsets 0, 8, 12, 10 against 0, 8, 4, 12. Border-jump score.

### 4.5 The fixed 62 s
Already planned as step 4 of doc 57. What I can add from the log and code [ours]:
- Encoding (10 s) depends only on the footage. It can be stored per person and stretch of footage.
- Pasting works on the full frame. Only the face area needs it.
- The raw faces are saved with compression and the video is encoded twice.
- Pasting and saving could run while the network works.
- **Saving:** **15 to 25 s** [guess]. No picture risk if the output is checked to be identical. 4 to 6 hours.

## 5. Ready-made few-step models

| Model | Passes | Weights | Memory reported | Speed reported | Fits 6 GB? |
|---|---|---|---|---|---|
| **VidDub** (Nov 2026) | 2 | yes, 5.5 GB of files | 13.8 GB peak, H20 | 6.1 frames/s whole chain; LatentSync 2.2 with 20 passes | Not as released. Maybe with 8-bit weights, swapping and tiled decoding [guess] |
| TBDub (Sept 2026) | 2 | yes, 12.6 GB | 15.0 GB with swapping | 7.1 frames/s, H20 | No |
| Lip Forcing 1.3B | 2 | **still not released**, only 14B | 37 GB for 14B | 31 frames/s claimed for 1.3B | Unknown |
| SyncAnyone | 1 to 4 | none found | not stated | not stated | Unknown |
| FlashLips | 1 | none found | not stated | over 100 frames/s | Cannot test |
| LatentSync 2-pass (BonFrame) | 2, no guidance | **not openly available** | not stated | not stated | See below |

Sources: VidDub S11, S12; TBDub S13, S14; Lip Forcing S15, S16; SyncAnyone S17; FlashLips [snippet]; BonFrame S18.

**VidDub in more detail** [opened: S11, S12]
- Built on Wan 2.1 1.3B. Works at 512 px, 24 frames per second, 81 frames at least (3.4 s).
- **Its own blind test against LatentSync 1.6** (15 raters, 50 sources; wins for VidDub / wins for LatentSync / ties): sync 123/4/23, realism 124/19/7, identity 46/100/4, stability 47/101/2, **overall 73/77/0**.
- So it follows speech better and keeps the person less well. The authors say so themselves. These are the authors' own numbers; nobody else has confirmed them.
- **Speed for us:** 6.1 against 2.2 is 2.8 times against 20 passes. Against 10 passes it is perhaps 1.6 times [guess]. Swapping on an 8 GB card would eat part of that.
- **Licence:** individuals may use it, also commercially. Companies, web apps and hosted services need written permission. That is a problem for an app. It corrects the older note in file C, which only mentioned personal and academic use.
- **Effort:** 1 to 2 days. **First test:** none on our card yet. Judge by eye the authors' sample clips next to LatentSync, looking at identity.

**LatentSync 2-pass (BonFrame)** [opened: S18]
- One developer published settings for 2-pass versions of LatentSync 1.5 and 1.6 (512 px, noise steps 951 and 401, no guidance).
- The open folder held only a 7 MB plan of the network, without the weights. The rest is an encrypted file. The 1.6 version was removed on 15 September 2026 and replaced by a TBDub version.
- No licence is stated. **Do not try to open the encrypted file.** Asking the developer is the only proper route.
- What it does show: someone got LatentSync 1.6 to run in 2 passes. No quality evidence exists.

## 6. LCM, Hyper-SD, Lightning and DMD add-ons for SD 1.5

**Verdict: long shot.**
- **For:** the LCM add-on's page shows it working on the normal SD 1.5 inpainting model (9 input channels) in 4 passes [opened: S19]. The diffusers guide pairs it with AnimateDiff motion layers [snippet]. So extra input channels and motion layers alone do not rule it out.
- **Against:**
  - LatentSync's sound attention takes 384 numbers where SD 1.5 expects 768 [ours, `stage2_512.yaml`]. Those parts of the add-on do not fit and must be left out.
  - The network was trained further for faces, and its motion layers never saw such large jumps.
  - The add-on was made for text pictures. The talking-head papers I found all trained their own few-step version. One first tried LCM and got blur [snippet].
- **Saving if it worked:** 4 passes without guidance is about 23 network runs instead of 114, so 174 to about 35 s, minus **139 s**.
- **Risk to teeth and lips:** high. Blur is already our main fault.
- **Effort:** 3 hours plus a small download, which needs the owner's yes. **Test:** one clip, 4 and 6 passes, look at stills. Stop at once if soft.
- Hyper-SD, Lightning and DMD: same objections. I found no test of any on a lip-sync model.

## 7. Weak or useless for us

| Idea | Verdict |
|---|---|
| **Reusing only the motion layers** | "Streamlined Inference" reuses the last motion layers and beats DeepCache at equal steps on AnimateDiff (FVD 784 against 840, original 759) with 13 of 25 steps [opened: S20]. For us at most 27 % of work in half the passes = 23 s. Clashes with moving borders. Keep as plan B if DeepCache fails. Its public code page does not mention this part. |
| **DeepCache-type reuse with few passes** | LightCache measured DeepCache on AnimateDiff-Lightning, 8 passes: only 1.34 times faster, SSIM 0.715. On SVD with 25 passes: 1.65 times, SSIM 0.926 [opened: S21]. So caching and few passes fight each other. Expect less from P50 after P46. |
| **Encoder reuse ("Faster Diffusion")** | 19 % faster on SD 1.5 with 20 passes when run one after the other; the 43 % needs parallel runs and more memory [opened: S22]. Same family as DeepCache, smaller gain. |
| **TeaCache** | Supported list has transformer models only, no SD 1.5, SVD or AnimateDiff [opened: S23]. Useless here. |
| **FORA** | For transformers; the abstract gives no numbers [opened, abstract: S24]. Useless here. |
| **Pyramid Attention Broadcast** | 1.25 to 1.58 times on video transformers, and quality falls at the fast settings [opened: S25]. Our attention share is smaller. Skip. |
| **SyncCache** | 3.3 to 4.1 times on audio-driven portraits, sync kept, but 40 to 50 passes and very large transformers. No code found [opened: S26]. Its useful lesson: always recompute the sound layers. They are only 2 % of our work. |
| **Block Caching** | No open code linked [opened, abstract: S27]. Skip. |
| **Token merging (ToMe)** | Only 7 % faster on SD 1.5 at this size in one test (2.42 to 2.26 s) [opened: S22]. The full-size attention is 11 % of our work. Merging blurs. Skip. |
| **Computing middle layers for every second frame (FIS-DiT)** | 2.1 to 2.4 times on Wan 2.2 with 4 passes, small score loss [opened: S28]. Fits few passes well. For us the deep layers are about 34 % of work: half of that in 7 of 10 passes = 12 % = 20 s. Never shown on our network type. Interesting for a paper, later. |
| **Low resolution first** | Bottleneck Sampling and RALU report 2 to 7 times, but only on transformers with another noise recipe [S29 opened, S30 snippet]. Three small passes would save about 40 s on paper. Version 1.6 was trained at 512 px. High risk of softness. Low priority. |
| **Tiny picture decoder (TAESD)** | Its author says it "tends to fudge fine details" [opened: S31]. Best case saves the 10 to 20 s of decoding, 4 to 8 %. It attacks teeth texture directly. No. |
| **Every second frame plus a smarter interpolator (RIFE)** | Would halve the network work (87 s). RIFE is MIT licensed [opened: S32]. I found no test of it on teeth or lip closures. A B, P or M closure may last only one or two frames, and an interpolator cannot invent one it never saw. We already saw harm in Spanish. No. |
| **Fewer frames where little happens (VGDFR)** | 1.2 to 3 times on HunyuanVideo, but the result differs clearly from the original (PSNR 15 to 20) [opened: S33]. No. |
| **Real frames during silence** | Only works if the real mouth is closed at that moment, and only saves whole 16-frame blocks. Hooks have little silence. Trimming silence at the ends does the same job for free. |
| **Reusing an earlier clip of the same person** | Only face alignment (already done) and encoding (10 s) can be reused safely. The network's inner results depend on the new sound. |

## 8. What can be combined

- **4.1, 4.2 and 4.4** change different things and can be stacked. So can **4.5**.
- **4.3 replaces P49.** Pick one.
- **Fewer passes and any reuse trick compete.** With 7 passes there are fewer passes left to reuse, and neighbours differ more.
- **DeepCache with moving borders** needs storage per frame (3c).

Arithmetic for the 3 s clip:

| Step | Everything works | Cautious |
|---|---|---|
| Start, network | 174 s | 174 s |
| Better plan | 7 passes: 122 | 8 passes: 139 |
| Crop after pass 2 | 98 | 118 |
| Reuse guidance in 3 of 7 passes, or 3 of 8 | 77 | 96, or 118 if it fails |
| Tidier blocks | 68 | not counted |
| Fixed part | 40 | 45 |
| **Total** | **about 108 s** | **about 141 to 163 s** |

**I would plan with 140 to 165 s, a cut of 30 to 40 %.** The left column needs everything to pass at once, which is unlikely. For 5 s and 8 s clips the network share is larger and tidy blocks help less, so a similar percentage is reasonable but unmeasured.

Small losses add up. Judge every step against the 20-pass picture, not against the step before.

## 9. Suggested order

1. 4.1, starting with "drop the last pass". It is nearly free and also makes P46 fairer.
2. 4.3 as an extra arm in P49, since that test is already prepared.
3. 4.2, with the colour check first.
4. 4.4 together with the choice of clip length.
5. 4.5 at any time; it cannot hurt the picture.

Each needs its pass rule and the design audit from `docs/RESEARCH_RULES.md` before it runs.

## 10. What I could not verify

- Any of these savings on our card. All are arithmetic.
- Any published test of these solvers, crops or reuse tricks on LatentSync with numbers.
- VidDub under 8 GB, or its behaviour in half precision on our older card. No public report found.
- VidDub's and TBDub's quality claims. They come from their own authors.
- Whether SD 1.5 few-step add-ons do anything useful on LatentSync.
- The licences of SIGE, RegionE, FasterCache, LightCache and FMEDiffusion. GitHub reports none or a non-standard one.
- Why picture decoding sometimes takes twice as long in our log.
- The search was wide but not complete. A newer small model could have been missed.

## Sources

Opened:
- S1 Common noise schedules are flawed: https://arxiv.org/html/2305.08891
- S2 DPM-Solver++: https://arxiv.org/html/2211.01095v3 (first part of the page)
- S3 Align Your Steps, how-to: https://research.nvidia.com/labs/toronto-ai/AlignYourSteps/howto.html
- S4 Align Your Steps, paper: https://ar5iv.labs.arxiv.org/html/2404.14507 (first part)
- S5 LatentSync issue 365: https://github.com/bytedance/LatentSync/issues/365
- S6 SIGE: https://ar5iv.labs.arxiv.org/html/2211.02048 ; code https://github.com/lmxyy/sige
- S7 RegionE: https://arxiv.org/html/2510.25590v1
- S8 LightningCP: https://arxiv.org/html/2509.00052v2
- S9 FasterCache: https://arxiv.org/html/2410.19355v2
- S10 Adaptive Guidance: https://arxiv.org/abs/2312.12487
- S11 VidDub paper: https://arxiv.org/pdf/2611.03404 (searched for the key tables, not read in full)
- S12 VidDub weights: https://huggingface.co/AIPeanutman/VidDub
- S13 TBDub code: https://github.com/TaoLiveAIGC/TBDub
- S14 TBDub paper page: https://huggingface.co/papers/2609.06144
- S15 Lip Forcing code: https://github.com/cvlab-kaist/LipForcing
- S16 Lip Forcing weights: https://huggingface.co/JinhyukJang/lipforcing
- S17 SyncAnyone: https://arxiv.org/html/2512.21736v3
- S18 BonFrame file list, history and settings files: https://huggingface.co/kingfang008/bonframe_lipsync-ONNX
- S19 LCM add-on for SD 1.5: https://huggingface.co/latent-consistency/lcm-lora-sdv1-5
- S20 Streamlined Inference: https://arxiv.org/html/2411.01171v1 ; code https://github.com/wuyushuwys/FMEDiffusion
- S21 LightCache: https://arxiv.org/html/2510.05367v1
- S22 Faster Diffusion: https://ar5iv.labs.arxiv.org/html/2312.09608 ; code (Apache-2.0) https://github.com/hutaiHang/Faster-Diffusion
- S23 TeaCache: https://github.com/ali-vilab/TeaCache
- S24 FORA: https://arxiv.org/abs/2407.01425
- S25 Pyramid Attention Broadcast: https://arxiv.org/html/2408.12588
- S26 SyncCache: https://arxiv.org/html/2606.30849
- S27 Block Caching: https://arxiv.org/abs/2312.03209
- S28 FIS-DiT: https://arxiv.org/html/2605.11869
- S29 Bottleneck Sampling: https://arxiv.org/html/2503.18940
- S31 TAESD (MIT): https://github.com/madebyollin/taesd
- S32 Practical-RIFE (MIT): https://github.com/hzwer/Practical-RIFE
- S33 VGDFR: https://arxiv.org/html/2504.12259v1

Search result only:
- S30 RALU: https://arxiv.org/abs/2507.08422
- FlashLips project page: https://azinonos.github.io/FlashLips/
- Diffusers guide on the LCM add-on: https://huggingface.co/docs/diffusers/main/en/using-diffusers/inference_with_lcm_lora
- MagicInfinite (LCM gave blur): https://arxiv.org/html/2503.05978v1
- Paper saying FasterCache shows visible faults: https://arxiv.org/html/2603.22286

Our own files: `docs/research/57-compute-plan-short-clips.md`, `harness/eval/profile_latentsync.py`, `ai-video-work/runs/profile_v2.csv`, and in `ai-video-work/LatentSync16`: `configs/scheduler_config.json`, `configs/unet/stage2_512.yaml`, `latentsync/models/resnet.py`, `latentsync/pipelines/lipsync_pipeline.py`, `latentsync/utils/mask.png`.
