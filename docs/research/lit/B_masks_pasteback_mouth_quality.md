# Lit review B: masks, paste-back, mouth quality (2026-12-21)

Tags: [read page] = I read the arXiv/HTML/code page text; [abstract only] = only abstract/search summary. Several pages were read through a summarizer, so numbers are as reported to me; re-check before citing in a paper.

## 1. Masks, mask-free methods, paste-back

Key distinction: most papers study the INPUT mask (what the generator is shown during training/inference). Our finding changes only the PASTE-BACK mask (which pixels of the generated face replace the real frame). Different problem; papers below are close but not identical.

- **MuseTalk** (arXiv 2410.10122, 2024) [abstract only + repo code read]. Generator sees a lower-half-masked 256x256 face. Official `musetalk/utils/blending.py`: face-parsing mask, `upper_boundary_ratio=0.5` (keeps lower half of the parsed face), crop expanded x1.5, Gaussian-blur feather (kernel ~5% of crop width), then `Image.paste` with that alpha. So the default paste-back is a feathered lower-face region, not a mouth region. README only exposes `bbox_shift` (mask upper edge; changes mouth openness) and suggests GFPGAN for resolution. No paper ablation of paste-back mask found.
- **KeySync** (2505.00497, 2025) [read page]. Input-mask ablation (cross-sync): mouth-only mask gives better CMMD 0.077 but severe leakage (LipLeak 0.38, LipScore 0.23); full lower face CMMD 0.743 (quality much worse); their eye-to-bottom box mask gives LipLeak 0.16, LipScore 0.48. No paste-back/compositing described. Leakage: model infers mouth opening from mask position over time. LipLeak = share of open-mouth frames when given silent audio.
- **HighSync** (2605.16918, 2026) [read page]. Per-frame crop box height tracks mouth aperture and leaks lip state; fix = fixed crop height per video. Ablation LSE-C 3.15 -> 7.02 with normalized crop + masked attention. This matches our own earlier finding that MuseTalk's chin-based crop leaks mouth opening. No paste-back step.
- **UniSync** (2603.03882, 2026) [read page]. Mask-free training, but inference uses mask-based blending: raw binary mask tightly around the mouth, dilated and Gaussian-blurred to a soft weight, weighted blend of generated and original frame. States direct pasting gives "visible outline artifacts" and mask boundaries cause seams/colour shifts. Ablation "w/o Gaussian": FID 14.84 vs 12.98, FVD 191 vs 142. **Closest published match to our tight + feathered paste.** Differs: diffusion model, plus latent injection; no human preference test vs lower-face paste.
- **X-Dub** (2512.25066, ICML 2026) [abstract only]. Mask-free editing via generated paired data; claims masks destroy context and leak lip shape. +16% Sync-C on own benchmark. **SyncAnyone** (2512.21736) [abstract only]: stage 1 masked inpainting, stage 2 mask-free tuning on pseudo-pairs; says masks leave artifacts in surrounding regions. **TBDub** (2609.06144) [abstract only]: X-Dub follow-up, distilled to 2 steps. **EdiDub** (2505.23406) [abstract only]: edit not inpaint; mouth-only super-resolution stage.
- **FlashLips** (2512.20033, CVPR 2026) [abstract only]: mask-free one-step latent editor, 100 FPS. **OmniSync** (2505.21448) [abstract only]: mask-free DiT; says masks cannot fully stop lip-shape leakage. **JOLT3D** (2507.20452) [abstract only]: edits chin contour separately to avoid mouth-mask artifacts. **EfficientSync** (2608.18832, 2026) [abstract only]: "lip sync is a local edit"; edit only the mouth, reuse reference textures, shifted adaptive masking to blend into background.
- **LatentSync** (2412.09262) [abstract/search only]: 13-channel input incl. 1 mask channel; larger mask forces reliance on audio (mask-size argument, shortcut learning). Paste-back not covered in what I read. **Diff2Lip** (2308.09716) [abstract only]: masked-source inpainting; mask details not verified. **IP-LAP** (2305.08293) [abstract only]: lower-half completion. **DINet** (2303.03988) [abstract only]: deformation + inpainting; compositing not verified. **Wav2Lip** (2008.10010) not re-checked here.

## 2. Mouth/teeth quality restoration

- **HDTR-Net** (2309.07495, 2023) [abstract only]: plug-in teeth restoration for any talking-face generator, ~3x faster than SR face restoration.
- **VideoReTalking** (2211.14758, SIGGRAPH Asia 2022) [abstract/search only]: three stages incl. face enhancement; pipeline includes teeth enhancement.
- **EdiDub**: SR only on edited lip region [abstract only].
- **RGOR "Beyond Lip Sync"** (2609.38019, Sept 2026, under review) [abstract only]: generic generators (incl. MuseTalk 1.5, Wav2Lip) give "average" blurry mouths; conditions on person's own enrollment frames and HD mouth patches bypassing the VAE.
- GFPGAN/CodeFormer in lip-sync: widely used in repos (MuseTalk README suggests GFPGAN; Wav2Lip-HD style forks), but I found no paper with a controlled ablation of it. Do not claim otherwise.

## 3. Retrieval / real-mouth library

- **Video Rewrite** (Bregler, Covell, Slaney, SIGGRAPH 1997) [abstract/search only]: triphone-indexed real mouth clips stitched onto background footage. Original idea.
- **SyncTalkFace** (2211.00924, AAAI 2022) [abstract only]: audio-lip memory of phoneme-level lip features (feature memory, not pixel retrieval).
- **Song et al. 2023** (2309.00030) [abstract only]: semi-parametric retrieve-warp-refine renderer for dubbing from little footage.
- **2011.03530** (multilingual dubbing) [search summary]: ~10 reference frames, soft attention. **DINet**: 5 reference faces deformed.
- **EfficientSync** and **RGOR** (2026): reference/own-footage mouth textures. Real-mouth reuse is an active 2026 line; we should not claim it as new.

## Novelty verdict

1. Tight mouth mask + Gaussian-feathered alpha blend onto the original frame is published practice (UniSync 2603.03882 does exactly mask, dilate, blur, blend, with an ablation). Not novel.
2. The general view "lip sync is a local edit, keep the rest of the real frame" is published (EfficientSync, EdiDub, mask-free papers). Not novel.
3. Leakage from crop/mask geometry is published (KeySync, HighSync). Our chin-crop finding is a confirmation.
4. I found NO paper that evaluates replacing the paste-back mask of an already-trained model (MuseTalk) at inference, with no training, nor a human-preference test of it. Absence in my search (about 20 queries/pages, mostly abstracts) is not proof; the "ring colour match" step alone I could not check, and Poisson/colour-transfer seam blending is standard image compositing.
5. Safe claim: "For MuseTalk 1.5, swapping the default feathered lower-face paste-back for a tight mouth-only feathered paste improves human-judged mouth sharpness at zero training cost" (empirical, one model, our rater counts). Cite UniSync/KeySync as related; do not claim the mask idea or a new method.
6. Unsafe claims: "novel mask", "first mouth-only paste", "mask-free", anything on leakage-free sync, or beating X-Dub/KeySync (never compared). Check also that tight paste does not worsen sync (our SyncNet check says confidence drops).
