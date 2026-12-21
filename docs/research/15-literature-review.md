# 15 - Literature review (started 2026-12-21)

Method: web search + page reads by sub-agents. Tags: [read] = the agent read the page text, [abstract] = abstract page only, [summary] = model-made summary of a long page (less reliable). Parts A/B/C from other agents go in `docs/research/lit/` and get merged here when they finish. Nothing here is peer-reviewed by us; check any number before quoting it.

## 1. Why we are not using FlashLips or Lip Forcing (answer to the owner)

**FlashLips** (arXiv 2512.20033, CVPR 2026) [read]
- Code and weights: NOT released ("Code coming soon" on the project page). We cannot run it. Re-check later.
- One-step editor in the SDXL VAE latent space, trained with reconstruction losses only (no GAN, no diffusion), 250 M parameters (U-Net) or 150 M (transformer). "Mask-free": a second fine-tuning stage teaches it to change only the lips.
- Speed: 109 FPS (U-Net) on an H100. No VRAM number, no consumer GPU number.
- Trained on 8x H100 for 11 M iterations, English datasets only (HDTF, CelebV, MEAD...). No non-English test, no phoneme/bilabial test.
- Its own limits: teeth and fine detail are a weakness (one-step) [summary]; no teeth or closure metric.
- MuseTalk is NOT in its comparison tables (LatentSync, KeySync, TalkLip, IP-LAP, Diff2Lip, DiffDub are).

**Lip Forcing** (arXiv 2606.11180, KAIST) [read]
- Only the 14B student is released. Needs about 37 GB (precomputed text embeddings) to 50 GB of GPU memory. Impossible on 8 GB.
- The 1.3B student (31 FPS on H100) is "coming soon"; the paper gives 8.8 GB allocated on an H100 even for that one, so it likely needs 12 GB+ even if released.
- Built on Wan 2.1 + OmniAvatar, 512 px, needs a mask (LatentSync's mask.png) and paste-back, English-only evaluation, no closure or teeth analysis.
- Weight licence unclear (code Apache-2.0, but datasets non-commercial).
- Useful for us: its tables put MuseTalk at Sync-C 7.94 (ground truth 7.95) but FID 9.68 vs 6.9 for LatentSync, and its human study (MOS) rates MuseTalk lowest on quality (3.34) and naturalness (3.16); LatentSync 3.54/3.53; Lip Forcing 14B 4.33/4.32. That agrees with what we see: MuseTalk is fast and in sync but looks worse.

**Other 2026 papers** (abstracts only [abstract])
- TBDub (2609.06144): 2-step distilled video DiT, code AND weights on Hugging Face (TaoLiveAIGC/TBDub). 7 FPS on an H20 at 512 px; VRAM not stated. Targets "oral-detail preservation". Candidate to test, but a video DiT is likely too big for 8 GB.
- VidDub (2611.03404): 2-step student, code linked, dataset "will be released". Weights not mentioned.
- ComplexSync (2609.29225): single-step, >70 FPS, no code mentioned.
- SoulX-FlashHead (2602.07449): 1.3B streaming talking-head (portrait from audio, not dubbing into a video), 96 FPS on an RTX 4090 (Lite). Not our task.
- StableDub, SayAnything, "No Distillation Needed": no code, nothing on closure or non-English.

## 2. Reading of the landscape so far
- The real frontier (2026) is few-step distilled video models (Lip Forcing, TBDub, FlashLips). All are trained on English and evaluated on English; none reports bilabial closure or Spanish. Their gains are in FVD/FID and speed on H100/H200-class GPUs.
- Nothing released that fits in 8 GB except the MuseTalk / LatentSync family (to be checked in part C).
- Our niche is therefore not "beat the frontier". It is "what can be done with released small models on a laptop, and what do they get wrong in a language the frontier never tested".

## 3. Findings from the three topic reviews (full notes in `docs/research/lit/`)
Tags as above. These were done by sub-agents mostly from abstracts and some full pages; verify any number before quoting.

### A. Closure, languages, metrics (`lit/A_closure_language_metrics.md`)
- Lip-closure rate on B/P/M exists only for 3D face meshes (Audio2Face-3D, 2508.16401) [read]. In video: HighSync (2605.16918) has a closure score on SILENT audio (MuseTalk 0.68, LatentSync 0.81) [read]; PVSync (2610.09223) scores visemes and correlates with humans better than LSE-C (0.83 vs 0.34), code "upon acceptance" [read].
- Multilingual: MuEx/MTFB (2510.06612, 12 languages incl. Spanish) blames English-dominated data but does not test MuseTalk or LatentSync [read]. MultiTalk (2406.14272) shows English-trained 3D models degrade on Italian/French [read].
- NOT found anywhere: closure rate per language for MuseTalk or LatentSync; a link from Whisper/wav2vec features to Spanish closure; any report of a systematic +1 frame (40 ms) SyncNet offset.
- SyncNet critiques: not shift-invariant (2405.04327); Wav2Lip tops LSE-C yet loses with humans. Human studies in this field are small (5-10 raters).
- Silent-audio tests expose "lip leakage" from the crop (2511.08613; HighSync) - a control we should add.

### B. Masks, paste-back, mouth quality (`lit/B_masks_pasteback_mouth_quality.md`)
- Closest prior art for our paste-back: UniSync (2603.03882): tight mouth mask, dilate, Gaussian blur, weighted blend; its ablation without blur is worse [read]. So "tight mask + feather" is PUBLISHED.
- KeySync (2505.00497) ablates the INPUT mask: mouth-only mask = best image quality but severe lip leakage (LipLeak 0.38, LipScore 0.23) [read]. A warning that a tight mask can leak/lose sync, which matches our lower SyncNet confidence with tight paste.
- HighSync (2605.16918): crop height tracks mouth opening and leaks lip state - same as our chin-crop finding, so ours is a confirmation, not new.
- Real-mouth retrieval is a crowded line (Video Rewrite 1997, SyncTalkFace, retrieve-warp-refine 2309.00030, DINet, EfficientSync, RGOR 2609.38019 which says MuseTalk 1.5 gives blurry "average" mouths) [abstract].
- No controlled GFPGAN/CodeFormer ablation found in any lip-sync paper.
- Safe claim: "for MuseTalk 1.5, a tight feathered mouth-only paste-back beats the default lower-face paste-back by human judgment, with no training", scoped to one model, citing UniSync and KeySync. Not claimable: a new mask, "mask-free", leak-free sync. Ring colour match: not found, but standard compositing.

### C. Efficiency and runnable models (`lit/C_efficiency_runnable_models.md`)
- Released and possibly runnable with tricks: TBDub (Apache-2.0, 2-step student, 12.6 GB DiT file, ~15 GiB peak at 512 px, has CPU offload); VidDub (Wan2.1-VACE-1.3B based, 2 DMD steps, README says 16-20 GB+, source-available licence). Both would need 8-bit weights or offload for 8 GB; untested by anyone.
- Not runnable: Lip Forcing (14B only, 1.3B "coming soon"), FlashLips (no code), X-Dub (~21 GB), ComplexSync/TurboTalk/Hallo-Live (no code confirmed).
- Wan-based models: the Wan VAE does not support slicing/tiling in diffusers, so our VAE-slicing trick would not carry over.
- Our 6.7 -> ~2.1-2.7 GB result: no paper found that reports 5 steps + sequential guidance + VAE slicing + int8 on a lip-sync model with a memory table and sync parity. Not found is not proven absent. Each ingredient is generic: the contribution is a measured engineering ablation.
- Published LSE numbers are self-reported on other clips: any new model must be run on our own yardstick.

## 4. What this changes
1. We did not miss a drop-in model: the "frontier" models are not runnable on 8 GB or not released. Re-check Lip Forcing 1.3B and FlashLips code monthly.
2. Our tight-paste recipe is a re-discovery (UniSync) applied to MuseTalk, with a human test. Say so. KeySync says to expect leakage; we should test with silent audio and report the SyncNet drop.
3. The open, unclaimed ground is MEASUREMENT: closure per language on released small models, the +1 frame offset, and the fact that MuseTalk rarely closes the lips even on silent audio (see journal 2026-12-21). CORRECTION: the earlier 'Spanish closes 7% vs English 42%' claim is WITHDRAWN (flawed metric, report section 8) and P1 found lips already close well on this presenter; do not present a Spanish gap as a finding until a calibrated test shows one.
4. Next experiments suggested by the review: (a) silent-audio leak test for official vs tight paste; (b) closure per language on more voices/faces with a calibrated metric (the old Spanish claim is withdrawn, so this is a fresh test); (c) try TBDub/VidDub 8-bit on a short chunk (needs owner OK for downloading 10+ GB; disk is tight); (d) Whisper vs other audio features as the cause of the Spanish gap.

## 5. Waves 1 and 2 (added 2026-12-21 evening): 14 deeper reports, merged
Files in `lit/`: D1 MuseTalk code/issues, D2 LatentSync code/issues, D3 mouth/teeth realism, D4 efficiency on 8 GB Turing, D5 evaluation and data, D6 audio features and alignment, D7 compositing and temporal, D8 alternatives and community, E1 what viewers/clients care about, E2 lateral ideas, E3 lip perception science, E4 real-time avatar stacks, E5 delivery and compression, E6 independent audit of OUR work. Tags in each file: read page / abstract only / snippet / inference; treat snippets as unverified.

### 5.1 Things that change what we do
1. **Audit E6 (most important).** Our "two faces" were one face. The tight paste costs about 1.3 SyncNet confidence points (36/36 sentences; P13) and our eye tests used original speech, not dubbing. Real jaw/cheek motion left in the frame is the leading explanation (P16 tests it). Report corrected.
2. **Perception science (E3).** BT.1359: audio early by more than ~45 ms is detectable, audio late by up to ~125 ms is not; our SyncNet +1 frame (lips late = audio early by ~40 ms) sits at the edge. P14 tests shifting audio later (free fix). Viewers prefer over-articulated to under-articulated mouths; /p b m/ closures are where poor animation shows (abstract-level). Spanish intervocalic /b/ is often an approximant with no full closure, so a low Spanish closure rate may be partly real Spanish (supports our withdrawal of the 7%-vs-42% claim; closure metric must be split by phoneme and calibrated on real Spanish footage). THEval (2025): SyncNet LSE has weak correlation with human realism judgments, mouth-crop quality/dynamics composite correlates 0.87: our eye-first stance is supported; the best cheap proxy judge is mouth-crop quality (MUSIQ-like).
3. **Viewers/clients (E1).** No study ranks which flaw viewers punish first. Likely tells: synthetic voice (cloned voices pass listening tests, generic AI voices do not; owner already said the computer voice sounds fake), timing, mouth sharpness at phone size. Burned-in captions are expected (69% watch with sound off in public, 2019 survey). EU AI Act Art. 50 transparency applies since 2 Aug 2026: label by design. Price anchors: HeyGen Creator $29/mo, Synthesia Starter $19/mo. No demand data for agents/physios: interviews needed.
4. **Delivery (E5).** Platforms transcode to about 720p-class and 1-8 Mbps; blur survives compression, fine seams/halos mostly disappear, temporal flicker is the bigger risk. At 720p a 256-px MuseTalk crop is upscaled only 0.8-1.1x, so the blur gap shrinks; our review clips are watched on a PC, not the real chain. Add a delivery-proxy test (three ffmpeg recipes in E5) to every eye test; master settings should add +faststart, BT.709 tag, closed GOP, 48 kHz AAC.
5. **Cheap code-level leads in MuseTalk (D1, D7).** (a) inference encodes frames with random `latent_dist.sample()`, training used `.mode()` -> P15. (b) crop `extra_margin`/shared-margin leakage and per-frame chin-driven crop rescaling -> try a fixed or smoothed crop box. (c) start-of-clip glitch from 4-step zero left padding of the Whisper window -> prepend 0.4 s silence, drop first frames. (d) known: model keeps the previous mouth shape in pauses (issue #32), so closed lips in silence are a known weakness, not our discovery. (e) frequency-aware/Laplacian-pyramid blend, Lab colour match, One-Euro smoothing of landmarks and seam metrics for the paste.
6. **Speed (D4, E4).** Warm 10 s run about 67 s; likely 25-35 s with: profile the paste step (per-frame DWPose at paste time is the biggest unmeasured cost; no other project does a model call there), overlap paste+encode with the UNet in threads (up to ~10 s), warm server (~10 s), x264 veryfast or NVENC (1-4 s), skip silent frames. DeepCache/TeaCache/ToMe do not apply to a one-step model. TAESD decoder swap is an A/B candidate. Our 2.1-2.7 GB peak is below every published number we found.
7. **Open ground for us.** Measurement papers on MuseTalk/LatentSync: no one reports a constant +1 frame SyncNet offset or per-language closure for these models; no one has swapped LatentSync's first-stage composite for a tight soft mouth mask (D2). Lip Forcing/FlashLips remain unreachable (no code / 37-50 GB).
8. **Lateral ideas (E2), ranked.** B-roll cutaways on hard words; patch only failed-closure frames; best-of-N with a mouth-crop judge validated on owner ratings; script rewrite/pauses/slower speech; mouth-size sweep; retrieval by SyncNet embedding; match platform size/fps; bilabial-friendly word list. Not worth it: closure guidance, distilling MuseTalk, mesh/sprite rigs, more fine-tuning, Lip Forcing.
9. **Data for more faces (D5, needs the owner's OK to download).** TalkVid-Bench (500 clips, CC BY-NC 4.0, with ethnicity/age/gender/language), Wikitongues (~60 Spanish videos CC BY-SA/BY-NC), HDTF (CC BY 4.0). Local voices: Qwen3-TTS (Apache-2.0, Spanish), Kokoro (Apache-2.0); XTTS-v2/F5 are non-commercial.

### 5.2 Queue implied (each needs a pre-registered rule before running, one GPU job at a time)
Running/queued now: P16 (jaw-motion source windows), P14 (audio advance 0/40/80 ms), P15 (mode vs sample latents). Next candidates: dubbing eye test on existing P13 clips (0 GPU; needs 3+ raters), start-of-clip silence pre-roll, fixed/smoothed crop box, Laplacian-pyramid seam blend, delivery-proxy re-check of tight vs usual paste, paste-step profiling, listening-pose source clip, mux-chain control, SyncNet calibration with +-1/2 frame audio shifts, real second/third/fourth faces (needs consenting people or the owner's OK to download).
