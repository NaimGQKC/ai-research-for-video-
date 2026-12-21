# D2 - LatentSync code, paper and issues deep dive (2026-12-21)

Tags: [read code: file ~line] [read issue/PR #N] [read page] [abstract only] [inference - my guess]. Line numbers are approximate (fetch tool gives no numbers). "not found" = searched, nothing there.

## 1. How the code works (facts)

**Pipeline** (`latentsync/pipelines/lipsync_pipeline.py`)
- Chunks of 16 frames, no overlap, last chunk shorter and unpadded [read code: pipeline ~400-415]. Each chunk denoised and decoded alone, no state carried over; only link = shared initial noise [read code: ~170-184, 455].
- Initial noise = ONE frame of noise repeated over all frames of the whole video (`latents.repeat(1,1,num_frames,...)`), sliced per chunk [read code: prepare_latents ~170]. Every frame starts from the same noise.
- CFG is batched: `cat([latents]*2)`, uncond = zeros audio embedding, `noise_uncond + g*(noise_audio - noise_uncond)` [read code ~440-460]. Sequential CFG is not in upstream.
- Defaults: steps 20, guidance 1.5 in pipeline/inference.sh, but `scripts/inference.py` argparse default guidance is 1.0 [read code: inference.py]. fp16 only if `get_device_capability()[0] > 7`, so Turing (7.5, our 2080 Super) falls back to fp32 in the stock script [read code: inference.py ~34; confirmed by issue #374]. Our fp16 is therefore a known fix.
- VAE slicing exists (`enable_vae_slicing`) but is never called [read code; #374]. DeepCache is only in `scripts/inference.py` (`--enable_deepcache`, interval 3, branch 0); inference.sh turns it on [read code]. No torch.compile, no offload, no xformers.
- Audio: Whisper tiny encoder (384-d) or small (768-d, needs retrain, maintainer says swapping dims breaks it) [read code: audio2feature ~13; read issue #159]. Features at 50/s, 10 rows (200 ms window) per frame: shape (16,10,384) per chunk [read code ~38-40]. Whole audio goes through `model.transcribe` for encoder embeddings.
- Frame order/looping: audio longer than video = ping-pong (forward/backward) loop, no crossfade [read code: loop_video ~277].

**The mask (this matters for us).** `latentsync/utils/mask.png` (I viewed the image): a FIXED black "U" in a 256x256 canvas. Black (generated) region starts ~36% down from the top, spans almost the full width, with a white notch for the nose in the top middle, and a rounded bottom (whole chin/jaw). So the model regenerates the entire lower face (cheeks, jaw, chin, mouth), not just the lips [read image of mask.png]. Paper text says mask "covers the entire face", fixed position and shape, not landmark-based because moving landmarks leak lip cues [read page: arXiv HTML 3.1] - the code image shows it is the lower face only.
- Model input = 13 channels: noisy latent 4 + mask 1 + masked-frame 4 + reference-frame 4 [read code: train_unet ~320; paper].
- Binary mask, nearest-downsampled to latent size [read code: train_unet]. No feathering at crop level.

**Paste-back is two stages.**
1. Crop level: `decoded * masks + ref_pixels * (1-masks)` (hard U edge, VAE-decoded pixels only inside the U; outside = original crop pixels) [read code: paste_surrounding_pixels_back ~230, call site in loop].
2. Frame level: `AlignRestore.restore_img` warps the whole aligned square back, with a FULL-RECTANGLE mask, eroded (radius = 2*(sqrt(area)//20)) then Gaussian-blurred (kernel 2*w_edge+1), alpha blend; erosion on CPU via cv2 [read code: affine_transform.py ~44-96]. Crop is 75x100 template scaled by 2.8 (~210x280 at 256) then resized to a square 256 (aspect change, then bicubic back) [read code ~14-18, image_processor ~57-75].
- Landmark/alignment smoothing: recursive filter on translation only, 0.2 new / 0.8 old; rotation/scale not smoothed [read code: affine_transform ~141]. Detector = InsightFace-style 106 landmarks, errors out if no face in any frame [read code: image_processor ~52-62].
- Face crop at 256 (1.5) or 512 (1.6) comes from the same code; no quality restore step exists in the official repo (#375 asks, no answer).

**Training facts** [read code: train_unet.py, unet_dataset.py; configs]
- Loss = recon MSE (epsilon) + 0.05 * SyncNet (pixel space, lower half, cosine) + 0.1 * LPIPS-VGG (lower half) + 10 * TREPA (VideoMAE-v2 features, MSE, 224 px). Stage 2 trains only temporal ("motion_modules") + audio attention layers; stage 1 all UNet, no VAE decode.
- Training reference frame = a DIFFERENT, non-overlapping window of the same video [read code: unet_dataset ~72-80]. At inference the reference is the same frames as the ones being edited (ref_pixel_values from the same faces) [read code: pipeline ~417]. [inference - my guess] This train/inference gap lets the original mouth shape/teeth leak via the reference latent.
- Audio dropout for CFG: not found in train_unet.py or unet_dataset.py.
- Paper: StableSyncNet 91% -> 94% on HDTF; batch 1024 converges, 128 stuck at 0.69; TREPA FVD 176.4 -> 162.7; pixel-space SyncNet conf 8.9 vs latent-space 7.9 vs none 4.6 [read page: arXiv HTML]. Data: VoxCeleb2 + HDTF, HyperIQA filter, 256 px.
- 1.5 vs 1.6: 1.5 (256 px) added the temporal layer fix, Chinese data, stage-2 efficient training; 1.6 = SAME architecture, upgraded data, 512 px, "to address blurry teeth and lips" [read page: HF cards]. README: inference min 8 GB (1.5), 18 GB (1.6) [read page]. 1.6 inference.sh points to stage2_512.yaml, so main branch default is 1.6.

## 2. Issues and PRs (what people hit)

- **Teeth/mouth blur:** #67 (32 comments): blur across frame, re-encoding (crf 18/0, yuv444) removed some degradation; GFPGAN/GPEN makes teeth look "almost closed/speaking through teeth", mask-edge colour mismatch, Reactor adds teeth artefacts; users blame VoxCeleb2 low-res crops and VAE reconstruction (user hypotheses, maintainer: "there is indeed a problem", no root cause). #125 same, no maintainer fix. #375 (open, Nov 2026): 1.6, static looped plate; mouth Laplacian sharpness 18-20 vs ~32 original, teeth smear, blow-out at guidance 4.5, mouth-corner bloom; GPEN-512 helps sharpness not bloom; no answer. #328 blurry mask region at max settings, open. #297/#195 mask visible; 512 training needs well over 7.5k steps, config/weights mismatch.
- **Mouth-corner whitening:** #315: guidance 1 removes it but weakens lip motion; one user guesses the feathered blend mask boundary, not the diffusion output (unconfirmed). #277: 1.6 "flashes around the mouth"; maintainer: lower guidance to ~1.5.
- **Memory:** #374 (T4): fp16 + VAE slicing = 5.46 GiB peak on 364 frames (0.20 fps); +DeepCache 7.85 GiB. #314: 1.6 does not fit 8 GB. #336: Windows 1.6 low VRAM produces garbage mouth with no error; fix = use 1.5. #326: VRAM grows per chunk during decode/paste; fix = move frames to CPU; #367 (open PR) streams restored frames to the writer (CPU RAM O(1)). #50 (closed): composition step used 42 GB RAM for 16 s, fixed by maintainer.
- **Speed:** DeepCache PR #230 merged (4090: ~10 -> ~20 it/s; lower cache_interval = faster but worse; no metrics). PR #295 torch.compile open: UNet 200 -> 100 ms/step, VAE 250 -> 110 ms/chunk, ~1 min compile (GPU not stated). Issue/PR #365/#366 TensorRT-RTX (RTX 5070 Ti): exact 20 steps 32.5% faster, peak 12.6 GB; on a 30 s clip 12/8/4 steps = 66/72/78% faster; 12 and 8 steps stayed close on SSIM/LPIPS/DISTS, 4 steps had the largest drift; 24 frames is the max chunk, 25-31 fail; ONNX Runtime SD fusions unusable. #137: low GPU use on Windows, no fix.
- **Jitter/seams:** README warns high guidance gives distortion/jitter. #67: box/landmark jitter; double extraction + Kalman smoothing helped (one user). #326: independent chunks leave audible seams; suggestion = overlap >= 4 frames (about 100 ms, the audio window). Chunk-boundary jitter issue as such: not found.
- **Face detection:** #44, #107, #264, #207, #115: any frame without a detected face aborts; workarounds = skip frame or reuse previous detection (a RunPod worker PR), MediaPipe detector fork. Cartoons fail.
- **Non-English:** no Spanish/other-language issue found. #159: Whisper small breaks the model (needs retraining). Chinese data added in 1.5 because of reports [read page].
- **Quantisation/forks:** no PyTorch int8/fp8 LatentSync fork found. `audio.cpp` has a GGML/GGUF port: `latentsync-1.6-q8_0-f16.gguf` (Q8 for UNet linears, rest F16), `mem_saver` = release components between stages + run the two CFG branches sequentially, `cache_interval` DeepCache, `frames_per_chunk` 1-24; notes cached steps "may change lip detail", mem_saver gives small numerical drift [read page: audio.cpp docs]. ComfyUI wrappers: step advice 10-15 = faster/lower quality, VRAM 20 GB for 1.6 [read page]. MLX port exists (Apple).

## 3. Our tricks vs the community

| Trick | Known? |
|---|---|
| fp16 on Turing | Known (#374 patch). |
| VAE slicing | Known (#374; function exists, unused). |
| Sequential CFG | Known only in audio.cpp `mem_saver`; not in PyTorch upstream. |
| 8-bit weights | Known as Q8_0 GGUF in audio.cpp; PyTorch int8 not found. Our 2.1-2.7 GB peak is lower than any number I found (5.5 GiB). |
| 5 steps | Reducing steps is known; 8-12 steps tested clean, 4 drifts (#365). 5 is at the drift edge; our same-SyncNet result is consistent. |
| Mask-only paste, better encode | Parts known: crf/yuv444 re-encode (#67); GPEN/mask-edge talk. Full tight-mouth composite: not found. |

Better/untried by us: DeepCache (merged, 2x), torch.compile (PR #295), TensorRT (#366, 50-series oriented, Turing support not verified), chunk overlap, CPU frame streaming (only matters for long clips), 1.6 + all memory tricks.

## 4. Can the paste-back take our tight-mask idea?

Yes, at composite only. The UNet must keep the U mask as input (trained on it; changing it is out of distribution - [inference]). But `paste_surrounding_pixels_back(decoded, ref, 1-masks)` accepts any mask: pass a soft mouth-only mask (lip-landmark hull + margin, Gaussian-feathered) so the jaw, cheeks and chin keep ORIGINAL pixels, and only mouth pixels come from the VAE. Then `restore_img` stays (or use a mouth-sized ROI paste). Risks: (a) generated jaw/chin motion is dropped, so a widely opened mouth may sit on an unmoved chin (our MuseTalk chin-leak lesson in reverse); (b) the 256/512 decoded patch tone must match (feather + colour match); (c) #67 users report lips-only SAM compositing "looks out of place". Mitigate with margin sweep (what P13 already does). Upstream has no such option; no PR touches it.

## 5. What explains teeth looking strange (ranked)

1. [inference, supported by #67 user hypotheses + HF 1.6 card] Resolution + VAE: sd-vae-ft-mse is 8x downsampled; at a 256 crop the teeth are a few latent cells, and training data is low-res VoxCeleb2/HDTF with a loose HyperIQA>40 filter. 1.6 card says 512 was trained to fix blurry teeth/lips. Fix route: 1.6.
2. [read code] The model regenerates the whole lower face and the only information about the person's real teeth is a 4-channel reference latent; at training that reference is another time window, at inference it is the same frame (mismatch) so teeth are redrawn plausibly, not copied.
3. [read issue #375/#315] Guidance: teeth blow out at high guidance (4.5), corners whiten, lips weak at 1.0. Our 1.5-2.0 is inside the stable band but near the whitening one.
4. [read #365] Fewer steps lose detail; 4 steps = most drift. Our 5 steps plus Q8 weights could be removing fine teeth texture [inference - not measured by us on teeth specifically].
5. [read code] Hard crop-level U edge, then eroded/blurred full-square blend; non-uniform squeeze (210x280 to 256 square and back). Teeth seams and mouth-corner halo can come from here, not from the model (user guess in #315).
6. [read #375] Static/looped input: no real motion in the plate worsens smear.
7. Post-restorers (GFPGAN/GPEN) are NOT the fix: users report closed-looking, "talking through teeth".

## 6. Ranked experiment list

1. **Mouth-only soft composite on LatentSync** (crop-level paste mask replaced, margin sweep, keep UNet mask). Gain: high (removes seams/corner bloom, keeps real jaw). Cost: low (one function). Risk: chin mismatch on wide vowels.
2. **Reference-frame swap**: use a different frame (closed-mouth with visible teeth, or a frame far away) as reference instead of the same frames; matches training. Gain: medium (teeth fidelity, less original-mouth leak). Cost: low. Risk: identity/lighting mismatch.
3. **Steps x guidance matrix on teeth metric**: steps 5/8/12, guidance 1.5/2.0/2.5, plus Q8 on/off, scoring mouth Laplacian sharpness + SyncNet + a teeth-glare % (as #375 does). Gain: medium (finds where teeth are lost). Cost: low. Risk: none.
4. **LatentSync 1.6 (512) + our memory stack + experiment 1.** We already know it fits in 8 GB but is 2-3x slower. Gain: medium-high on teeth. Cost: medium (time). Risk: #336 silent garbage on low VRAM; check.
5. **Chunk overlap (4-8 frames) + crossfade**, plus Kalman/EMA smoothing of the crop box (rotation/scale too). Gain: medium for jitter at 16-frame joins. Cost: low-medium. Risk: sync dip at overlap.
6. **DeepCache (interval 2-3) at 8-10 steps vs plain 5 steps** at equal wall time. Gain: speed/quality tradeoff. Cost: low (flag exists). Risk: "changes lip detail"; interval 3 at 5 steps likely harms.
7. **torch.compile on UNet/VAE** (PR #295 shows ~2x). Gain: speed only. Cost: medium (triton on Windows). Risk: high setup risk, recompile on short last chunk.
8. **CPU-streamed restore (PR #367) + 1-pass GPU erosion** for speed of the paste stage. Gain: speed/RAM on long clips. Cost: low. Risk: low.

Not found: any LatentSync quality metric for non-English; any LatentSync distilled checkpoint (Lip Forcing / ComplexSync exist as separate papers, not read here).
