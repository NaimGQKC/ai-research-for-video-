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

## 3. Open points (filled in when A/B/C finish)
- A: closure / Spanish / metrics prior work.
- B: tight-mask and paste-back prior art, mouth restoration, real-mouth retrieval (proper novelty verdict).
- C: which released models fit 8 GB, quantisation/step reduction prior art.
