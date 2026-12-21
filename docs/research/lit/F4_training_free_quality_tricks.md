# F4 - Training-free, inference-time tricks for a sharper MuseTalk 1.5 mouth

Date: 2026-12-21. Read-only literature pass. Tags: [read page] = I fetched and read the page; [abstract only]; [snippet] = search-result text only; [inference] = my reasoning, not a source. "Not found" means I did not find it, not that it does not exist.

## 0. Facts about our model that change the answer (from the MuseTalk code and README)

- The UNet is called with `timesteps = torch.tensor([0])`, no noise is sampled or added, one pass per batch [read page: scripts/inference.py]. So there is NO noise level to manipulate and no diffusion-style diversity. The only randomness in the whole pipeline is `latent_dist.sample()` in the VAE encoder [read page: musetalk/models/vae.py].
- The VAE is `sd-vae-ft-mse`; the model "is trained in the latent space of ft-mse-vae"; face region 256x256 [read page: README].
- The reference latent is the same frame, unmasked (ref and masked latents are concatenated on channels) [read page: vae.py `get_latents_for_unet`]. So the real mouth of the source frame is always visible to the UNet through the reference channels.
- CORRECTION to our working assumption "L1-style training": the README says 1.5 "integrates training with perceptual loss, GAN loss, and sync loss" (no weights given) [read page]. The blur is therefore more likely from 256 px, the 8x VAE and training data than from a pure L1 loss [inference].
- A one-step regression-style net has almost no generative diversity. That kills most "ensemble over samples" ideas (see 1.1).

## 1. Technique by technique

### 1.1 Ensembling / averaging
- Mechanism: run N variants (different `sample()` draws, sub-pixel crop jitter, h-flip, different reference frame) and average latents or pixels, or pick the best by a proxy.
- Literature: averaging reduces noise and variance but smooths detail [snippet, generic]. EDSR's geometric self-ensemble (flip/rotate, average 8 outputs) gives gains comparable to a model ensemble [read snippet]; SRZoo reports geometric self-ensemble "harmful to perceptual quality" though it reduces distortion [snippet]. So it raises PSNR-type numbers and does not buy sharpness [inference from snippets].
- For us: the only noise source is the encoder posterior sample; its spread is unknown to me (no published magnitude found; one LatentHDR snippet calls VAE stochasticity "near-deterministic" for its own VAE, not SD's) [snippet]. Expect nearly identical outputs, so averaging does nothing, and jitter/flip variants need re-alignment or they blur edges.
- Cost: N x UNet (core UNet ~17 s per 10 s clip in our run, so N=4 is ~68 s) [from CLAUDE.md]. VRAM unchanged.
- Expected: sharpness flat or lower; flicker lower; sync unchanged. Best-of-N by Laplacian selects noise/artifacts [inference]. Use only as a falsification control.
- Novelty: not found in MuseTalk issues.

### 1.2 `mode()` instead of `sample()` for encoding
- Mechanism: deterministic encoding as in training (review finding D1). HF "retrieve_latents" style code exposes both; VTBench's SD VAE wrapper defaults to mode [snippet].
- Evidence: no ablation found for lip-sync or inpainting. Amodal-VAE supplement says the sample-vs-mode gap shrinks as the occluded area shrinks [snippet, unrelated task].
- Cost: zero; cache latents anyway. Expected: less per-frame mouth jitter; sharpness effect small [inference]. Sync should be unchanged.
- Novelty: raised internally only; not found in community issues.

### 1.3 VAE decoder swaps
- Compatible family (same latent space as ft-mse): `sd-vae-ft-mse` was fine-tuned from the original kl-f8, "only the decoder part was finetuned", checkpoints are a "drop-in replacement" [read page: HF sd-vae-ft-mse]. So original kl-f8 and ft-EMA decoders are exact drop-ins. Card numbers (COCO 256, rFID/PSNR): original 4.99/23.4, ft-EMA 4.42/23.8, ft-MSE 4.70/24.5 [read page]. The differences are small; ft-MSE is described as somewhat smoother [snippet].
- TAESD: compatible with SD1/2 latents; decoder 1.22M vs 49.49M params; marked "High-quality details: No"; "generates new details for each frame so the results will flicker a bit" [read page]. Use for speed, not sharpness.
- Consistency decoder (DALL-E 3): "improve decoding for Stable Diffusion VAEs", 0.7B params F16, example uses SD1.5; step count and speed not stated [read page]. Generative decoder, so it can invent teeth and is stochastic per frame [inference]; fix its seed per clip to limit flicker.
- Not compatible: SDXL, SD3, Flux VAEs (different latents) [inference; TAESD page confirms separate weights per family]. MuseTalk issue #292 only ran reconstruction tests with SDXL/SD3/Flux VAEs (residual images, no metrics, no fix) [read page].
- Risk: the UNet was trained against the ft-mse decoder, so colour or contrast can shift with another decoder [inference]. Check mean Lab shift.
- VRAM: ft-EMA/original same as now. Consistency decoder: ~1.4 GB weights plus activations at 256 px [inference].
- Sync: decoder change does not touch the UNet, so SyncNet change should be small, but SyncNet reads pixels, so verify.
- Novelty: swap-for-sharpness result not found in MuseTalk issues (#292 asks, no answer).

### 1.4 Latent-space sharpening / frequency boosting
- Evidence: FreSca scales frequency bands, but of the CFG noise difference during denoising, not for one-step outputs [snippet]. FiDeSR splits latents by Butterworth filters but is trained [snippet]. PixelRush (training-free, few-step) injects noise to fight over-smoothing [snippet]. None applies to a deterministic one-step inpainter.
- A latent HF boost on a 32x32 latent maps to unpredictable pixel edges (8x VAE) [inference]. Expect halos and teeth edge artifacts. Not recommended before pixel-space sharpening, which we already use.

### 1.5 Decoder-side HF transplant (wavelet / Laplacian pyramid) from the source frame
- Evidence: StableSR's wavelet colour fix swaps LOW frequencies from the source into the output (reverse direction) and is a post-hoc, training-free option [read snippet]. VideoReTalking uses multi-band Laplacian pyramid blending [from D3 notes]. I found no paper evaluating HF transplant into a generated mouth.
- Critical point [inference]: high-frequency bands of a mouth ROI are the lip edges and tooth gaps, which are phoneme-specific. Copying them from the source frame re-imports the SOURCE mouth shape (ghost lips, wrong-audio leak). Safe variants: (a) transplant HF only for skin/lip texture, estimated from adjacent skin outside the mouth mask (cheek/chin/philtrum), as band-limited grain or spectrum-matched noise, not structure; (b) transplant from a shape-matched real mouth (that is our P5-P7 library work, already judged not needed).
- Cost: negligible (CPU). Sync: should not change if only grain-level bands are added; must be tested with wrong-audio.

### 1.6 Test-time reference selection
- EfficientSync STAR picks references by sharpness/diversity but sits on a multi-reference model [from D3 notes]. Our P12 (reference frame decides closure?) was negative (CLAUDE.md). Expected gain on sharpness: small. Low priority.
- TT-SAC (2605.25488, 25 May 2026) re-encodes the generator's own outputs as refined conditioning at test time, "parameter-free", gains claimed in sync, coherence, identity [abstract only]; no numbers or ensembling seen; evaluated models are talking-head generators, not MuseTalk. Feeding MuseTalk's own mouth back as reference would likely make mouths "sticky" because the reference mouth leaks [inference]. Not recommended.

### 1.7 Test-time latent optimisation
- No paper found doing SyncNet-gradient test-time refinement for lip sync (searched; TT-SAC and SyncEdit (2603.09084, training-free FlowEdit-style, annealed noise alignment) are the nearest, both for diffusion/portrait models) [snippet, abstract only].
- Cost: backprop through UNet+decoder at 256 px per frame; feasible on 8 GB in fp16 for 256 px only with checkpointing [inference], but seconds per frame. Optimising "sharpness" targets noise. Research-only, not an hour of work.

### 1.8 Guidance on audio for one-step
- Evidence: audio CFG is standard in diffusion lip-sync: LeapTalk best around 1.6, too large gives unnatural motion [snippet]; DreamTalk: sync falls past scale 2 [snippet]; OmniSync: stronger guidance helps sync but hurts texture, so uses mouth-localised, time-decaying guidance [snippet]. Our own overnight result: LatentSync guidance 2.0 beat 1.5 on sync and closure (CLAUDE.md).
- MuseTalk has no trained null-audio condition that I could find; zero audio features would be out of distribution [inference]. But REAL silence features are in distribution (our silent-audio test showed no source-mouth copying). So linear extrapolation `pred = pred_sil + w*(pred_audio - pred_sil)` on the latent is possible with w 1.2-2.0, restricted by the mouth mask. This is a linear extrapolation of a regression output, not true CFG; whether it helps is unknown [inference].
- Cost: 2x UNet; VRAM same (sequential) or +~2 GB batched. Effect on sharpness: unknown, could add contrast. Effect on sync: likely up on closure/articulation, risk of exaggerated opening.
- Novelty: not found in MuseTalk forks.

### 1.9 Crop zoom / second pass at higher resolution
- Mechanism: the generated detail is capped by the 256 px face crop; tighter crop = more pixels on the mouth. README itself says 256 is below the model's theoretical limit, and issue notes say blur grows when the 256 output is pasted onto a larger face (D1 notes #7, #28, #130, #319).
- A re-run of the UNet on its own upsampled output is unsafe: the reference channel then carries pass-1's mouth, which the net copies [inference]. A tighter FACE crop (remove ~10-25% margin) stays near-in-distribution; shot-size tests are in our not-yet-run list.
- Cost: none beyond landmarks. Risk: mask half-split moves relative to the mouth.
- Novelty: no discussion found.

### 1.10 Mouth-only super-resolution with temporal consistency
- Small nets: realesr-general-x4v3 (SRVGGNetCompact) ~1.21M params, third-party figures ~30 ms per 512x512 and ~125-157 MiB peak GPU [snippet]. BasicVSR++ size/VRAM: not found.
- Lip-sync evidence: WACV 2023 (Wav2Lip HD) says simply stacking existing SR on Wav2Lip output is sub-optimal [snippet]; a 2025 dubbing paper says generic video SR models "performed poorly" and only the lip region needs upscaling [snippet, paper not identified]. VideoReTalking: GAN-prior restoration "can cause identity changes and blurry teeth" and its own enhancer "small temporal jittering" [from D3 notes]. Per-frame GFPGAN/CodeFormer/RestoreFormer++ flicker; alignment smoothing (landmark average, k=3) lowers it, tested with a trained temporal net [from D3 notes, abstract of 2410.11828 read: "significant jitters ... noise-shape flickering"].
- LaDTalk (2410.00990): per-identity VQ-AE to recover HF from Wav2Lip, "a couple of consumer GPU hours", real time; trained, so out of scope [abstract only].
- Training-free flicker control I would try [inference]: apply SR on the aligned mouth crop, keep only the HF residual (SR - bicubic), EMA that residual over time (alpha ~0.5) in mouth-aligned coordinates, mask to lips/skin, and exclude the dark oral cavity.
- Sync: SR on a 256-px mouth should not change closure, but GAN SR can thicken or sharpen lip edges so check SyncNet.

## 2. Already tried in community? (links)
- #335 USM second pass "helps a lot" (one comment, no numbers); FaceFusion-style masking, no code shared: https://github.com/TMElyralab/MuseTalk/issues/335 [read page].
- #292 VAE detail loss; reconstruction-only comparison of SD1.5/SDXL/SD3/Flux VAEs, no fix, still open: https://github.com/TMElyralab/MuseTalk/issues/292 [read page].
- GFPGAN/CodeFormer: README suggestion; #244 jitter, #195 teeth vague, #423 scripts (from our D1/D8 notes, not re-read).
- Not found anywhere: decoder swap for sharpness, `mode()` encoding, audio-extrapolation guidance, tight-crop zoom, mouth-only SR with temporal EMA, ensembling/TTA.
- UnAvgLip (2503.06397) is the only MuseTalk-based multi-reference work I found: trained Identity Perceiver + ID-CrossAttn (~48M params, 10k steps), N = 1/4/8 reference images (averaged embeddings), default 4, "lip averaging" blurs teeth/moustache; no numbers on the reference ablation; lip-sync confidence "drops sharply" above lambda 0.5 [read page]. Weights availability: not found.

## 3. Ranked top experiments (each <1 h to code; matched conditions, >=30 clips/items per arm, pre-register; baseline = current tight paste; self-reconstruction on real audio gives a ground-truth mouth)
Metrics: S = Laplacian-variance ratio of mouth ROI to real (baseline ~0.31-0.37); Sync = SyncNet confidence (paired); C = B/P/M closure rate; F = temporal flicker (mean abs frame-diff of HF band in mouth ROI after landmark alignment); ID = ArcFace similarity; Wrong-audio leak = mouth opening with unrelated audio vs source opening.

1. Decoder swap (ft-EMA, original kl-f8; TAESD as speed arm). Pass: S rises >= 0.04 absolute (about +10-12% relative) AND LPIPS to real not worse by > 0.01 AND mean Lab colour shift in mouth ROI < 2 AND Sync within -0.3 AND C within 3 points. Fail on any: stop. Expectation: small (rFID gap 4.42 vs 4.70 on the card).
2. `mode()` encoding. Pass: F down >= 10% relative, S not down > 0.01, Sync within +/-0.2, C within 3 points. Cheap and unlocks caching.
3. Silence-referenced audio extrapolation, w in {1.25, 1.5, 2.0}, mouth-masked. Pass (w best): C up >= 5 points or Sync up >= 0.3, with S not down > 0.02, no halo, and blind pick >= 60% on 30 pairs; abort if Wrong-audio leak rises.
4. Tighter face crop (margin -10%, -20%). Pass: S up >= 0.04 absolute, Sync within -0.3, ID within -0.02, no mouth-mask misalignment visible (blind >= 60%).
5. Mouth-only compact SR on the HF residual with temporal EMA. Pass: S up >= 0.08 absolute, F <= 1.15 x baseline, ID within -0.02, Sync within -0.3, C unchanged within 3 points, blind >= 60% on 30 pairs. Highest upside, highest artifact risk.
6. Skin-grain / spectrum matching from adjacent real skin (not mouth structure). Pass: spectral-slope gap between generated mouth skin and neighbouring real skin shrinks >= 50%, Wrong-audio leak unchanged (+/-0.05), blind >= 60% "more real". Control inside this test: structural HF transplant from the source mouth must FAIL the leak check (expected, confirms the risk in 1.5).
Falsification arm (run with 1 or 2, cheap): N=4 jitter/h-flip averaging. Expect S flat or down and F down; if S rises >= 0.04 I am wrong about diversity.
Not ranked: latent HF boost (1.4), test-time optimisation (1.7), self-feedback reference (1.6), second-pass re-run (1.9).

## 4. Multi-reference ensembling and FlashLips
- FlashLips (2512.20033) reference ablation varies the number of reference lips-pose vectors fed to STAGE 2 (the audio-to-lips transformer), not the image editor [read page]. Cross-audio FVD 1 ref 41.38, 4 refs 29.40, 32 refs 25.16; ID 0.79 to 0.81 to 0.82; LipScore 0.40 to 0.37 to 0.32 (worse); HyperIQA 73.80 to 73.84 to 73.89 (flat) [read page, Table 3]. The paper's own explanation: more reference identity info "reduces the work done by audio-to-lips network"; no explanation given for the FVD drop [read page]. Chosen setting: 4.
- Lessons [inference]: (a) the gain is identity/distribution consistency, NOT image sharpness (HyperIQA flat) and it costs sync; (b) it works because the model was TRAINED with K references; MuseTalk takes exactly one (the same frame), so an inference-only version has no entry point. Closest hacks: averaging reference latents of K frames (mixes mouth shapes, likely blur), or choosing the reference per chunk (P12 negative). UnAvgLip's averaged identity embeddings need a trained adapter.
- I found no paper on averaging several GENERATED mouths from different references or noise samples for lip sync (searches returned multi-reference training methods: IP-LAP, 2409.05379 dual-attention renderer, EfficientSync, SyncAnyone) [snippet].

## What I could not verify
- Magnitude of SD-VAE posterior std (how much `sample()` differs from `mode()`); no published number found. Measure it directly first (one line: `latent_dist.std.mean()`).
- Whether ft-EMA or kl-f8 decoders actually look sharper on MuseTalk outputs; only generic COCO/LAION numbers found. Consistency-decoder step count and speed: not stated on the page.
- MuseTalk 1.5 loss weights, whether audio features were ever dropped in training (affects the CFG idea); BasicVSR++ size/VRAM; the 2025 dubbing paper that says VSR performed poorly (identified only via snippet); weights for UnAvgLip.
- Community issues beyond #292 and #335 were not re-read; "not found" for tried-before only reflects my searches (GitHub issue search is not indexed well).
- FlashLips appendix and last ~13k characters of the paper not read.
