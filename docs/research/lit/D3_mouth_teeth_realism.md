# D3 - Mouth interior, teeth and mouth-region realism (literature)

Date 2026-12-21. Sources: arXiv / IJCAI primary pages only. Tags: [read] = full-text HTML fetched (through a summarising fetch tool, so numbers are as reported by it, not eyeballed from the PDF); [abstract/snippet] = only abstract or search snippet; [inference] = my guess. Nothing downloaded or run.

## 1. Paper-by-paper (what they do about mouth/teeth)

**RGOR 2609.38019 (most relevant)** [read]. Says current systems output an "average mouth" not the person's own lips/teeth. Causes they name: nothing in training/eval asks for the person's own mouth (Intro); released LatentSync/MuseTalk/Wav2Lip inference code feeds the unmasked target frame as reference (App. C); VAE compresses 8x per side so a tooth spans a few latent cells and tooth gaps/lip creases are lost (Sec 3.3). Fixes (all trained, 4x RTX 5090): 16 per-frame references from an enrollment bank, preferring frames with teeth visible via a face parser (Sec 3.2); four full-res mouth crops (closed to wide open) read by a pixel-space encoder that bypasses the VAE (Sec 3.3); a judge that compares generated mouth vs reference mouth on a grey high-pass crop (Sec 3.4). Ablation Table 2: removing HD patches drops Tex ratio 0.858 to 0.815 and Open ratio 0.858 to 0.740; removing the judge drops Open ratio to 0.430. Metrics (cheap, see section 4): Tex ratio, Open ratio, MAE/LPIPS/DISTS in the oral box.

**EfficientSync 2608.18832** [read]. Argues generative decoders "hallucinate" teeth/lip wrinkles; deforms real reference pixels instead (Abstract, Sec I). STAR sampling (Sec III-B, Alg. 1): pick reference frames by variance-of-Laplacian sharpness plus mouth-topology diversity (mouth-aspect, width, teeth, cavity); preprocessing only, zero inference cost. Table V: sync peaks at 4 refs (cross-audio). Table I (A100): 166 FPS, 718 MB vs LatentSync 4.4 FPS / 11.7 GB. Metrics: VL (variance of Laplacian), FID/FVD/LPIPS/SSIM. Trained model; weights availability not checked.

**UniSync 2603.03882** [read]. Mask-free training, mask-based blending at inference: dilated mouth mask, Gaussian blur, alpha composite (Sec 3.3.2, Eq. 12). Ablation Table 3: removing Gaussian compositing is the worst row (FID 14.84, LSE-C 4.39 vs 12.98 / 5.09). No colour matching, no teeth discussion, no resolution stated. No-reference metrics NIQE/BRISQUE/HyperIQA used (Sec 4.2).

**KeySync 2505.00497** [read]. 512x512, SVD VAE. Notes latent-only training makes it "difficult to retain fine semantic details" so adds an RGB L2 loss on one frame (Sec 3.4); Table 9: CMMD 0.075 to 0.070, FVD 215.7 to 206.3. Mask extended up to nose/eyes beats mouth-only (leaks) and full lower face (Table 4). Inference-only: SAM2 occluder removal from the mask (Sec 3.5). Metrics: LipLeak (silent audio, fraction of frames with mouth-aspect-ratio > 0.25, Sec 4.2/App C), VL for blur because other metrics "do not capture blurriness". No teeth metric.

**HighSync 2605.16918** [read]. SD1.5, native 512, 64x64 latent. Credits teeth quality to 512 res plus pixel-space L2 after decoding (IV-E); no teeth-specific mechanism or mouth sharpness metric. Leakage fixes: constant crop-box height across the clip (box height varies with jaw opening and leaks mouth state), lossless PNG masks (III-B). Silence test Table III: MuseTalk 0.68 vs HighSync 0.93. Note: MuseTalk gets the best human "quality" score (4.34 vs 4.28, Table IV) but worst sync (3.14).

**X-Dub 2512.25066, SyncAnyone 2512.21736** [read, partly]. Both: mask-inpainting model makes pseudo-pairs, then a mask-free editor trained on real video as target, to kill boundary/blur artifacts around masks. X-Dub lip-weighted flow loss (Eq. 1), Gaussian-feathered compositing (App B.5), texture expert at low noise t in [0, 0.3] (Sec 3.3). Neither has a teeth mechanism or defines mouth metrics; SyncAnyone's text/figures only cover Fig. 5 blur qualitatively. Not directly usable on 8 GB.

**EdiDub 2505.23406** [read]. Super-resolution diffusion stage (64 to 224 px) is trained, takes whole face, not mouth-only; no teeth discussion; not isolated in ablations. Not useful as inference-only trick.

**MuseTalk v3 paper 2410.10122v3** [read]. Stage-1 L1/reconstruction gives "overly smoothed teeth" (Sec 3.4, Fig 4b); SyncNet loss alone gives blurry moving lips (Fig 4c); adversarial loss alone gives sharp teeth but copies the reference lip (Fig 4d). 256x256 crop, one-step generator (so no sampling noise to resolve detail). Inference blending: face-parsing mask, Gaussian-blurred edges (Supp Sec 5). Stated limitations: single-frame generation gives jitter; lip shape/colour not always preserved (Supp Sec 7). The fetch did not describe v1.5 changes [not found].

**LatentSync 2412.09262** [read]. LPIPS added because lips/teeth/facial hair need detail (Sec 3.1); notes latent-space SyncNet loses lip info in the VAE; reports Wav2Lip very blurry, MuseTalk loses beard detail (Sec 4.2). Same noise for all frames at inference (Sec 3.1).

**FlashLips 2512.20033** [read]. Frozen SDXL VAE stride 8; teeth/lip colour come from reference and target frames, not generated. Lips-mask L1 weight 100 vs lower-face 10 (Sec 3.1.3). Blames SDXL-VAE artifacts for a small user-study loss (App B). Only mouth metric: LipScore.

**HDTR-Net 2309.07495** [read]. Plug-in teeth/mouth restorer at 96x96 mouth crops, GAN + L1 + VGG; applied to Wav2Lip/MakeItTalk/PC-AVS/IP-LAP outputs (Sec 4.2). Explanation of blur: low-res training data (Sec 1). Per-frame time 0.0187 vs GFPGAN 1.2332 (Table 1, units unstated). Eight no-reference sharpness metrics (Brenner, Laplacian, SMD, SMD2, variance, energy, Vollath, entropy; formulas not given, all standard). Needs training; weights not checked.

**VideoReTalking 2211.14758** [read]. GAN-prior restoration directly applied "can cause identity changes and blurry teeth" (Sec 3.3); uses trained identity-aware enhancer + face-parser paste + multi-band Laplacian pyramid blending (Sec 3.4). Table 3 (HDTF): enhancer cut FID 6.47 to 3.33 and CPBD 0.2755 to 0.2873, but LSE-C fell 4.38 to 3.76; own limitation: "small temporal jittering and flashing" (Sec 5.4). Fig 6: "GFPGAN changes identity a lot".

**OrthoNet (IJCAI-25 p.211)** [read abstract+method/results]. Plug-and-play teeth module for talking-face outputs: teeth-mask-guided aligner + 30-frame long-term teeth memory + 4-frame ConvLSTM short-term memory; trained at 96x96 on 4xA6000. Table 1: TSM (teeth stability) e.g. Hallo2 0.686 to 0.813 (real 0.882); ECI (edge clarity) 3.953 to 4.249. Formula text did not decode; defined as shape consistency (perimeter-area, aspect, area) and Canny/Sobel edge sharpness. Weights/code not checked.

**Flicker of per-frame restorers 2410.11828** [read]. GFPGAN/RestoreFormer++/CodeFormer flicker (MSI 5.8-7.0, warping error 0.00092-0.00106 vs EDVR 0.00074, Table I); causes: GAN loss, no temporal info, landmark-alignment bias. Alignment smoothing (average landmarks over 2k+1 frames, k=3) lowers both flicker metrics with FID unchanged (Table III) - but only tested together with a trained temporal network. MSI formula direction looks inconsistent in text; verify before use.

**Teeth/oral 3D papers** [abstract/snippet only]: TalkingGaussian 2404.15264 (separate inside-mouth branch, teeth parser), GeoAvatar 2507.18155 (adds molar/palate/floor geometry), GaussianEmoTalker 2607.00959 (teeth as two billboards, upper anchored to head, lower to jaw), EmoTaG 2603.21332, SDTalk 2605.09956 (closed-mouth input lacks teeth Gaussians), TongueReenact 2607.28039 [read: FLAME has no oral interior; defines tongue-region LPIPS, T-LPIPS, flow jitter on mouth region, Tables 3-4]. All need per-identity 3D training; not for us. Idea worth stealing: teeth are rigid, upper teeth follow the head, lower follow jaw [inference: use as a temporal-stability prior].

Not found / not read: Wav2Lip-HD / GFPGAN pipeline write-ups (GitHub only, no paper fetched); X-Dub resolution/compute (cut off); a paper quantifying VAE 8x loss on teeth specifically (only RGOR's statement).

## 2. Why one-step small models give blurry mouths
- L1/reconstruction on an ambiguous target converges to an averaged, "overly smoothed" teeth image; MuseTalk says this itself (Sec 3.3/3.4) [read]. Regression to the mean is my wording, the paper does not use the phrase.
- VAE 8x per side: a tooth is a few latent cells (RGOR Sec 3.3) [read]. [inference] with a 256 crop and a mouth about a third of the width, the mouth is roughly 10x6 latent cells; decoding cannot restore high-frequency edges.
- Adversarial loss restores sharpness but copies the reference lip (MuseTalk Fig 4d) [read]; so MuseTalk's sharpness is capped by its loss mix.
- Reference/leakage: RGOR/HighSync say shared-reference or leakage training teaches copying not generating [read].
- Low-res training data (HDTR-Net Sec 1; VideoReTalking Sec 1) [read].

## 3. Cheap inference-time fixes: what evidence says
- Face-wide GAN restoration (GFPGAN): fixes blur (FID halves in VideoReTalking) but changes identity, flickers frame-wise, costs 1.2 s/frame (HDTR-Net Table 1) [read].
- Mouth-only restorer: HDTR-Net/OrthoNet style - need training; no weights verified.
- Reference/teeth selection by sharpness: EfficientSync STAR (VL sharpness + diversity) is free at inference, but sits on a multi-reference model; MuseTalk uses one reference. Our own P12 reference test was negative (git log), so expect small gain [inference].
- Landmark smoothing before alignment (k=3): only trained-network evidence [read]; cheap and plausible for our seam/glitch problem [inference].
- Blending: UniSync's Gaussian composite is its biggest ablation (Table 3); VideoReTalking uses Laplacian-pyramid blend [read]. Colour matching: none of UniSync/HighSync/FlashLips describes one [read] - so any colour/gamma step is our own [inference].
- Constant crop size across clip (HighSync III-B) removes a leak route and crop pumping [read]; free for us [inference].

## 4. Ranked experiment list (owner's eye / 8 GB cost / risk)
1. **Pixel-space mouth-only high-pass transplant**: sharpen only inside face-parser teeth+lip mask, edge-aware, pre-smoothed in time (flow-aligned EMA). Gain medium (blurry mouth is top complaint). Cost: CPU/GPU trivial. Risk: halos/shimmer (owner already saw "no clear difference" for global mild sharpening - so restrict to teeth mask and compare).
2. **Landmark/box smoothing (k=3) + constant crop size** before MuseTalk crop and paste mask. Gain medium for start-of-clip glitches and seam wobble [inference]. Cost: none. Risk: low.
3. **Seam repair**: multi-band Laplacian-pyramid blend + Lab mean/std match inside mask ring, instead of plain Gaussian alpha. Gain medium for "overlap seams over skin". Cost: CPU. Risk: low-medium.
4. **Sharpest-teeth reference selection** (VL + teeth-visible fraction by face parser, EfficientSync/RGOR style) for MuseTalk reference. Gain low-medium (P12 negative). Cost: preprocessing only. Risk: copies lip shape (MuseTalk Fig 4d), may hurt closure.
5. **Real-teeth patch transfer**: warp a sharp teeth crop from own footage onto generated mouth when teeth visible (mask from parser). Gain high if it works (RGOR/EfficientSync principle). Cost: moderate engineering, CPU. Risk: high (gaps, shading, mouth shape mismatch); related to P5-P7 real-mouth work already tried.
6. **Drop/hide first frames**: pad lead-in silence or discard first N generated frames and cross-fade from original [inference]. Gain on start glitches. Cost: nil. Risk: low; check whether glitch is single-frame jitter (MuseTalk Supp Sec 7).
7. **2x mouth re-run**: crop mouth at higher res, run LatentSync 1.6 (512) mouth-only, paste with tight mask. Gain medium-high, cost: 2-3x slower (already known to fit 8 GB), risk: mismatch with MuseTalk mouth pose; sync from another model.
8. **Lightweight trained mouth restorer** (HDTR-Net/OrthoNet idea) trained on own clips - ruled out until owner says; high cost/risk (no weights verified).

## 5. Metrics we could add (all local, cheap)
- Mouth-box variance of Laplacian (KeySync/EfficientSync) and Tex ratio = output HF energy / real-clip HF energy in the oral box (RGOR); needs a real reference clip (dubbed-self test).
- Open ratio = mouth-interior pixel area (face parser) output / real (RGOR); also teeth-visible fraction per clip.
- ECI-like edge clarity (Canny/Sobel on teeth mask) and TSM-like teeth shape stability (perimeter-area, aspect, area across frames) - OrthoNet; reimplement from description.
- Temporal: mouth-box warping error (optical flow) and T-LPIPS in mouth box (TongueReenact Table 3); landmark MSI (check formula direction).
- Silent-audio LipLeak (KeySync/HighSync) - we already have closure metrics.
- No-reference quality on mouth crop (NIQE/BRISQUE as UniSync/X-Dub; CPBD as VideoReTalking); note UniSync saw these favour the backbone prior over true fidelity.
- Seam score (my idea) [inference]: gradient/colour step across the paste-mask border, per frame.
- Caveat: PSNR rewards blur (RGOR); always pair sharpness metrics with sync/closure to catch over-sharpening and identity drift.
