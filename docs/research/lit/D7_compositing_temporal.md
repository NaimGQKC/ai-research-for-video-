# D7 - Compositing and temporal stability (literature + code reading)

Tags: [read page] = I read that page/code via fetch in this session; [abstract only] = only a search snippet/abstract; [inference] = my reasoning, not a source claim. "Not found" = searched, no evidence. Several PDFs (THEval, MuseTalk paper, FSGANv2, Perez 2003) would not parse as PDF; I used HTML copies where noted.

## 1. Seam hiding (training-free, cheap)

**OpenCV seamlessClone.** Signature `cv::seamlessClone(src, dst, mask, Point p, blend, flags)`; flags NORMAL_CLONE=1, MIXED_CLONE=2, MONOCHROME_TRANSFER=3, plus *_WIDE =9/10/11 which only change the ROI computation (whole mask area instead of bounding rect) [abstract only, search snippet of OpenCV 5.x docs; docs.opencv.org itself returned 403]. NORMAL keeps source appearance; MIXED "combines structure from source and texture from destination, effective with loosely defined selections"; MONOCHROME swaps grayscale texture [abstract only]. Poisson editing solves with the destination as boundary condition (Perez et al. 2003) [abstract only]; Wikipedia notes whole-image solves shift colours slightly and an exact solution may not exist [read page]. [inference] For a mouth patch that is darker/different in colour, NORMAL spreads the boundary colour inward (good for seam, may wash lips/teeth); MIXED keeps the larger-magnitude gradient of source or destination, so it tends to keep skin texture near the edge and lip edges inside. Per-frame Poisson solves have different boundary data each frame, so colour can pulse over time (not tested anywhere I found; "not found" as evidence).

**Multi-band (Laplacian pyramid) blending.** Burt and Adelson 1983: decompose both images into band-pass bands, blend each band separately, recombine; transition width should be comparable to the wavelength of the lowest prominent frequency [abstract only]. [inference] This is the classic fix for "visible overlap over skin": a wide, soft transition for low frequencies (colour/shading) and a narrow one for high frequencies (texture, lip edge). OpenCV has no one-call function in the docs I read; `cv2.pyrDown/pyrUp` build it in ~20 lines (`cv2.detail_MultiBandBlender` exists in the stitching module, not verified here).

**Colour transfer.** Reinhard 2001: match mean and std per axis in lαβ [abstract only]; a Brown lab reproduces it in CIELAB [abstract only]. DeepFaceLab merger offers rct (Reinhard), lct, mkl, idt, sot and masked "-m" variants that compute stats under the mask only; default rct [abstract only, DeepWiki + code listing]. DeepFaceLab code: colour transfer is applied to the predicted face before warp-back; "seamless" mode skips it first [read page, raw MergeMasked.py]. [inference] Your ring-mean match is a DC-only (mean) version; std matching and a spatially varying low-frequency field are the next steps.

**Feather shape.** FaceFusion: box mask Gaussian sigma = 0.25 x blur_amount; occlusion/area/region masks: GaussianBlur sigma 5, clip [0.5,1], then (x-0.5)*2 (i.e. mask is first blurred, then the lower half is cut so the face core stays fully opaque and only the outer rim feathers) [read page, face_masker.py]. DeepFaceLab: erode/dilate with MORPH_ELLIPSE, then GaussianBlur(mask,(blur,blur),0) [read page]. MuseTalk v1.5 `get_image`: parsing-mask, lower-face crop, GaussianBlur kernel ~5% of crop width (`get_image_prepare_material`: ~10%) [read page]. No distance-transform or learned alpha in any of these; "learned alpha" for compositing: not found in this search.

**Mask source.** Landmarks hull (FaceFusion `create_area_mask`, convex hull of 68-pt subset) vs face parser (BiSeNet 512x512, `create_region_mask`) vs XSeg occlusion [read page]. FaceFusion lip-sync (Wav2Lip/EDTalk) composes masks with `numpy.minimum.reduce`, no colour matching, no temporal smoothing, plain `paste_back` = warp mask+crop with `warpAffine`, `region*(1-m)+face*m` [read page]. LivePortrait paste_back is the same linear blend with a crop-space mask warped by `M_c2o`; no feather logic in the paper; no smoothing in crop.py [read page]. Wav2Lip: raw slice assignment `f[y1:y2,x1:x2]=p`, no blending; boxes smoothed by forward mean window T=5 (`--nosmooth` disables) [read page]. So our tight-mask + feather + colour match is already ahead of the common open-source merge modes; none of them benchmark mouth-specific merge modes [not found].

## 2. Temporal stability

- **One-Euro filter** (Casiez, Roussel, Vogel, CHI 2012): speed-adaptive low-pass; tune fcmin to kill jitter at rest, beta to cut lag when moving. Procedure: beta=0, fcmin about 1 Hz, tune fcmin on slow motion, then raise beta (start 0.001 or 0.0001, step x10) [read page, gery.casiez.net/1euro]. At 25 fps lip landmarks, fcmin ~1-3 Hz is a starting guess [inference].
- **FSGANv2** extends the 1-Euro idea: motion-weighted temporal averaging, "the larger the motion, the less averaging", applied separately to box centre, box size, and each landmark face part [read page, ar5iv]. 
- **Alignment smoothing for video face restoration** (arXiv 2410.11828): replace each landmark by mean over 2k+1 centred frames; k=3 chosen; nearly identical frames can produce different landmarks which shifts restored output ("jitter and flicker") [read page]. Metrics there: MSI (landmark acceleration variance, 65 landmarks) and warping error with SpyNet flow [read page].
- **LivePortrait** smooths driving-video motion with a Kalman smoother (pykalman, random-walk, observation_variance 3e-7, process_variance 1e-5), only for driving video [read page]. Nothing smooths the paste-back mask.
- **Blind temporal consistency** (Lai et al. ECCV 2018): recurrent net, short- and long-term temporal losses, no flow at test time [abstract only]. Without short-term loss flicker is not removed [abstract only]. Only worth it if cheap post-filters fail.
- **MuseTalk** itself: single-frame generation => "some jitter" (README); the paper plans a temporal module [read page]. LatentSync: diffusion lip-sync has weaker temporal consistency; TREPA (VideoMAE-v2 features, 16-frame windows) is a training-time fix [abstract only]. Not usable post hoc.
- **Perceived twitching evidence:** THEval human study (Spearman): mouth visual quality 0.765, head-motion dynamics 0.763, silent-lip stability 0.484, lip dynamics 0.414 (n.s.); LSE-C/D, FID, FVD, LMD correlate weakly or negatively [read page, HTML]. No study isolates mouth flicker/jerk; MuseTalk's own user study only rates quality, identity, sync [abstract only]. [inference] Your "silent lip stability" check (mouth opening MAD during silence, Silero VAD >=300 ms) is a validated-ish extra metric to add.
- **Per-frame GFPGAN/CodeFormer flicker:** benchmark paper shows frame-by-frame image restorers lose temporal consistency and alignment bias is a cause [abstract only].
- **No source found** for EMA of masks or of colour offsets in lip-sync; both are [inference] but trivial: `m_t = a*m_new + (1-a)*m_prev` with a=0.3-0.5 adds ~1-2 frames lag.

## 3. Start-of-clip glitches

- MuseTalk audio path (raw code): Whisper features windowed 10 steps per frame; left pad = 4 **zero** steps (2 frames) before step 0, right pad = 12 zero steps [read page, audio_processor.py]. [inference] Whisper never sees zeros in training; real silence encodes differently, so the first ~2 frames get an out-of-distribution audio window. That could explain odd first-frame mouth shape. Test: prepend 0.3-0.5 s real silence/room tone, generate, and drop those frames.
- `scripts/inference.py`: no smoothing of landmarks/boxes; first frame is just start of the forward sequence; frames are ping-pong cycled (forward+reversed) for long audio [read page]. Crop box per frame is unfiltered, so frame-0 landmark error is not averaged out.
- Autoregressive video diffusion (Self-Forcing family) use attention sinks / first frames as anchors; this concerns drift, not your one-step case [abstract only]. Lip Forcing text I read had no cold-start discussion [read page, partial]. Standard fix in practice: warm-up/pre-roll and discard N frames [inference; no paper found].
- Also check frame 0 colour-match statistics (ring mean) and codec keyframe [inference].

## 4. Pose, occlusion, beards, teeth

- Similarity warp (`cv2.estimateAffinePartial2D`, RANSAC, ransacReprojThreshold=100, 5-pt template) with `BORDER_REPLICATE` for crop, mask warped with default border so outside = 0 [read page, FaceFusion face_helper.py]. LivePortrait uses the same crop->original affine `M_c2o`. Your rotation-aware warp matches practice.
- Occlusions: FaceFusion XSeg occlusion masks (min over models, blur sigma 5), combined by pixel-wise min with the mouth mask [read page]. For hands/mics, `numpy.minimum(mouth_mask, occlusion_mask)` is the standard recipe.
- MuseTalk README: moustache, lip shape and colour not well preserved [read page]; so beards and lip colour are model-side problems; compositing can only hide them via colour match restricted to lips/teeth.
- Glasses: not found as a documented issue in these sources.

## 5. Sharpness without halos/shimmer

- Guided filter (He, Sun, Tang): edge-preserving, "does not suffer from gradient reversal artifacts" (bilateral does) [abstract only]. [inference] Use `cv2.ximgproc.guidedFilter` (contrib) to build the base layer; boost detail = I - base; limits halos vs plain unsharp.
- Temporal: smooth the detail layer over time (EMA) or compute sharpening gain from a time-averaged blur estimate [inference].
- Real-ESRGAN `realesr-general-x4v3`: "tiny" SRVGGNetCompact (64 feat, 32 conv), usable at x1-x3, `-dn` blends weak/strong-denoise weights, "not too strong deblur" [read page/abstract]. 8 GB fine; per-frame so shimmer risk [inference].
- CodeFormer: `-w` 0-1; lower = higher quality, higher = more fidelity; video recommended `-w 1.0`; no temporal handling in the script (frame by frame) [read page]. Per-frame restorers flicker (see section 2); risk of hallucinated teeth [inference].
- MuseTalk authors themselves suggest GFPGAN-style SR as post-processing [read page]. NAFNet: not researched here.

## Ranked experiment list (gain for owner's eye / cost / risk)

1. **Seam metric harness first (no GPU).** Implement the rules below; run on current tight paste and on real footage as control. Cost: hours. Risk: none.
2. **Two-band blend:** low band (`cv2.GaussianBlur` sigma ~6-10 px at crop scale of the ring-corrected generated mouth) with wide feather; high band with current tight mask (sigma ~2.5). Or 4-level Laplacian pyramid (`pyrDown/pyrUp`) with mask pyramid. Gain high (overlap over skin), cost low, risk: ghosting of texture.
3. **Frequency-aware ring:** inside the feather ring take low-freq from generated, high-freq (skin texture) from original frame - targets "unnatural movement over overlap". Gain high, cost low, risk: slight mismatch of shading.
4. **Spatial colour field instead of ring mean:** per-channel difference map (original - generated) sampled in a ring 3-8 px outside mask, Gaussian-smoothed (sigma 8-12), applied inside; plus temporal EMA a=0.3 or One-Euro on the offset. Compare to Reinhard Lab std match (clip gain 0.8-1.25). Gain medium-high, cost low.
5. **Start-of-clip fix:** 0.4 s pre-roll of real silence, discard first 10 frames; compare frame 0-10 metrics vs rest. Gain high for glitch complaint, cost near zero, risk: none.
6. **Smooth mask geometry:** One-Euro (mincutoff 1.0 Hz, beta tuned 1e-3..1e-4 per Casiez procedure) or centred mean k=3 on the lip-hull landmarks / affine used for the mask; keep MuseTalk's own crop unchanged. Gain medium (contour jerk), cost low, risk lag at fast closures.
7. **MIXED_CLONE test:** `cv2.seamlessClone(src, dst, mask, centre, cv2.MIXED_CLONE)` on the mouth ROI with the existing mask eroded 2-3 px; compare to #2. Gain uncertain, risk temporal colour pulse; keep only if colour-step and flicker metrics pass.
8. **Temporal blend with flow:** `cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)` between consecutive composites, `cv2.remap` previous ROI, blend 0.25 where |flow| < 0.5 px (skin ring only, not lips). Gain medium on shimmer, risk ghosting, blur.
9. **Sharpening v2:** guided-filter base + EMA detail layer, gain limited (<=1.5), luminance only. Previous project result: plain mild sharpening = no clear difference, so expect small gain.
10. **Mouth-crop restorer** (CodeFormer w=1.0 or realesr-general-x4v3) with 0.5 blend to generated mouth and flow-warped temporal averaging. Highest risk (teeth hallucination, flicker), only after 2-5.

## Pre-registered rules we could use for seams

Fix thresholds from real footage before looking at results (RESEARCH_RULES: >=30 items, matched conditions, control).
- **Edge energy at border:** mean Sobel gradient magnitude in a +/-3 px band around the mask 0.5 contour of the composite divided by the same band on the untouched original frame (same mask). Pass: within the real-footage 5th-95th percentile of this ratio (e.g. <=1.15).
- **Colour step across seam:** CIEDE2000 (`skimage.color.deltaE_ciede2000`) between mean Lab of an inner band (2-5 px inside) and outer band (2-5 px outside); report composite minus original-frame value. Pass: <=2.0 or within real percentile (threshold must come from control, not from literature).
- **Texture continuity:** ratio of Laplacian variance in the feather ring vs adjacent skin outside; pass 0.8-1.25.
- **Temporal seam flicker:** std over time of mean L in the seam band after subtracting real-footage value; also flow warping error (DIS flow, as in arXiv 2410.11828) on the ROI. Pass: <= 1.2x real (1.0 = real).
- **Contour jerk:** your existing metric, plus mask-centroid third difference.
- **Start rule:** metrics over frames 0-9 <= 1.2x the median of the rest; no frame where inner-lip width deviates > k MAD from its 5-frame median.
- **Silent lip stability** (THEval-style): MAD of normalised mouth opening in >=300 ms silence.
- Human check: blind pairs, owner's eye, as in current rules; objective metrics only screen.

## Sources
OpenCV photo_clone (5.x docs via search), Perez 2003 (princeton.edu copy), Burt-Adelson 1983 (persci.mit.edu), Reinhard 2001 (northwestern.edu), gery.casiez.net/1euro, arxiv 2202.12972 (FSGANv2), arxiv 2410.11828, arxiv 2407.03168 (LivePortrait), arxiv 2412.09262 (LatentSync), arxiv 2511.04520 (THEval), arxiv 2410.10122 (MuseTalk), arxiv 1808.00449 (Lai), github: facefusion, DeepFaceLab merger/MergeMasked.py, MuseTalk (blending.py, audio_processor.py, scripts/inference.py), LivePortrait (crop.py, filter.py, live_portrait_pipeline.py), Wav2Lip inference.py, CodeFormer, Real-ESRGAN.
