# D1 - MuseTalk 1.5: code and issue dive (read 2026-12-21)

Sources: raw files of github.com/TMElyralab/MuseTalk (main), arXiv 2410.10122 (HTML), README, ~40 issues (open+closed) read via the GitHub API. Tags: [code f:line] = I read it; [issue #N]; [paper]; [guess] = my inference. Line numbers approximate. Not read: the `train_codes` branch of v1 (only quoted in issues). No Spanish-specific issue exists (searched "spanish": 0 hits).

## 1. What the code does (v1.5 inference)
- Crop: landmark box = x from face-contour landmarks, y1 = max(0, nose29 - (chin - nose29)) = 2*nose - chin, y2 = chin + `extra_margin`(10), then resized to 256x256 (Lanczos) [preprocessing.py ~113-125; inference.py ~170-175]. `bbox_shift` is forced to 0 for v15 [inference.py ~94]. So the crop height tracks the CHIN per frame: when the jaw drops, the crop gets taller and the visible upper face shrinks in the 256 crop.
- Input to UNet: lower half (rows 128-255 of the crop) set to -1, VAE-encoded, concatenated with the VAE latent of the SAME unmasked crop as "reference" (8 channels) [vae.py ~110-122]. Latents use `latent_dist.sample()` (random) [vae.py ~93]; training used `.mode()` (deterministic) [train.py ~266-281].
- Single UNet step (timestep 0), no diffusion, audio via cross-attention on 50 tokens x 384 (5 Whisper-tiny hidden states x 10 time steps). A sinusoidal positional encoding is ADDED to those tokens at inference [inference.py ~200; unet.py ~12-27]. In the v1.5 training code the audio tokens go straight into the UNet with no PE [train.py ~309; training_utils.py ~25-46]. A v1 maintainer said missing PE in train code was a mistake ("should be added in both") [issue #136]. Which one the released weights saw: not found.
- Audio window: Whisper token k = 20 ms. Frame t uses padded tokens [2t, 2t+10) with 4 zero tokens in front, i.e. original tokens [2t-4, 2t+6) = 80 ms before to 120 ms after frame start, centre 40t+20 ms [audio_processor.py ~48-92]. `audio_padding_length_left/right` = 2/2 (token count must stay 10 to match training). Training builds the identical window [training_utils.py process_audio_features ~187-198] - no window mismatch found. fps is cast with `int(fps)` and multiplier 50/fps; 25 fps gives exactly 2.0; maintainers: "use 25 fps video, alignment then matches training" [issue #297; audio_processor.py ~61-62].
- `delay_frame=0` in `datagen` shifts which SOURCE LATENT is paired with each audio chunk, not the audio [utils.py ~49-60]; it is not an audio-offset knob.
- Loop: frames+latents are ping-pong cycled [inference.py ~179-181] (maintainer: reversed on purpose for continuity, #153/#238).
- Paste (default): BiSeNet face parse on a 1.5x expanded crop; `jaw` mode = skin dilated by a cone kernel, eroded on the cheeks (cheek_width 90), plus lips; top half of the expanded crop removed; Gaussian blur kernel 0.05*crop width [blending.py ~35-90; face_parsing/__init__.py ~96-105]. Realtime path uses 0.1 (feathers 2x wider) - open issue #422 documents the mismatch.
- Final encode: temp mp4 at crf 18, then a second `ffmpeg -i audio -i video out.mp4` with default re-encode of both streams [inference.py ~231-237] = generation loss + AAC re-encode.

## 2. Training facts that matter
- Data: HDTF + VFHQ, ~24 h after SyncNet filtering, mostly English [paper; maintainer in issue #308: "mostly English"]. Spanish never trained; paper lists multilingual as future work.
- Stage 1: 200k steps, batch 32/GPU on 8 H20, lr 2e-5, loss L1(full 256 image) + 0.01 VGG, `crop_resize`. Stage 2: +20k steps, batch 2 x 16 frames, lr 5e-6, adds GAN 0.01, mouth-GAN 0.01, feature matching, SyncNet loss 0.05 (LatentSync SyncNet, 16 frames, lower half only) [stage1/2.yaml; train.py ~321-419; paper says lambda_adv 0.1 - code config says 0.01]. L1 is NOT mouth-weighted (v1 used pixel-L1 x2 on the lower half + latent L1, #80).
- Reference frame in training: `pose_similarity_and_mouth_dissimilarity` - jaw-contour-similar frames intersected with the 51% most inner-mouth-dissimilar frames, >=5 frames away [sample_method.py get_src_idx]. Maintainers: using the current frame would let the model copy the mouth from the reference [issue #200, #137]. At inference the reference IS the current frame - the mismatch our P12 targets.
- Dynamic margin: bottom edge of crop = chin + N(10,10) px, drawn INDEPENDENTLY for reference and target; the paper says a shared margin "leaks mouth-shape information via the nose position" (LSE-C 6.53 independent vs 4.95 shared) [paper ablation; dataset.py ~113-129, 382-395]. At inference reference and target share one crop.
- Mask for GAN/mouth loss: lip landmarks 48-67 box +10 px [dataset.py ~258-299]. Whole lower half is what the UNet regenerates; the "mask" at inference is only a paste mask.
- Frame-wise single-step regression with L1: no temporal module (stated limitation: "occasional jitter" [paper]).

## 3. Issues -> meaning for us -> cheap test
| Topic | What was said | For us |
|---|---|---|
| Mouth not closing on silence | Maintainers: training data speakers keep prior mouth shape in pauses, model "has not learned to close mouth when silent"; plan: swap silent spans for closed-mouth audio or add training data [issue #32, #52, #384]. Sieve: detect silence then change bbox_shift (v1 only) [#173/#144]. Users: padding with first (closed) frame works only for static posture [#32]. | Matches our half-open mouth. Test: detect silence (RMS), on those frames (a) replace Whisper tokens by tokens of a known closed-lip sound/room tone, or (b) cross-fade to the source frame with closed lips. |
| Quiver/jitter | Single-frame model, no temporal smoothing; GFPGAN raises jitter [#11, #98, #190, #244, #337, #389]. | Use `mode()` latents; smooth bbox; temporal filter on generated mouth crop. |
| Blur / teeth stuck | Face region > 256 px gets blurrier when pasted back; "model smooths faces", teeth stick together, no parameter to fix; fix = fine-tune or 512 model [#7, #28, #130, #319]. Post-fixes: USM sharpening [#335], GFPGAN/CodeFormer (teeth worse, "teeth blur remains" [#195]). Strong VAE swap worse in one user's try; SD3/Flux VAE reconstruction better in maintainer test [#292]. | Our tight paste addresses edge blur; test downscaling source face to ~256-320 px. |
| Lipsync offset/out of sync | One user: sync poor; claims paper's sync weight 3x - contradicted by config (0.05) [#140, unverified]. Non-25 fps is the documented misalignment source [#94, #297]. | See section 5. |
| Chinese/other language | Chinese "choppy" mouth; mostly-English data; fine-tuning needed [#308]; user training another language: loss stalled, out of sync [#146]. | Spanish weakness is expected; not a bug. |
| VRAM/fp16/speed | README: fp16 flag; 4 GB laptop 3050 Ti fp16 ~5 min for 8 s; real-time claim = 30 fps on V100 with preloaded data, UNet+VAE only [paper, README]. Pre/post-processing dominates: 4090 ~5 fps on a new clip [#248], cache landmarks [#59]. Batch should divide frame count; warm-up; 50 fps A100 [#377]. Distilled VAE decoder 190 fps but visibly worse [#377]. | Our cache+ROI paste is the right direction. README says fp16 slightly lower quality. |
| Black/odd mouth | Black box in mouth from chunked audio, unresolved [#400]. | Avoid very short chunks. |

## 4. Ranked experiment list (inference-time only)
1. **Latent `mode()` instead of `sample()`** (cache them). Gain: less per-frame mouth noise/jitter, maybe crisper; cost: 1 line + recache; risk: low. Metric: mouth-region temporal flicker + closure rate.
2. **extra_margin sweep {0,10,20,30}** (the v1.5 stand-in for bbox_shift; training saw N(10,10)). It moves the mask edge (crop centre = nose + margin/2) and chin scale. Gain: mouth openness/closure change; cost: no code; risk: low. Add variant: reference latent built with an independent margin from the masked latent (training regime), 3 s clips.
3. **Smoothed or fixed crop box** (low-pass the per-frame bbox, or use one box per clip for a still head) to remove the chin->crop-scale leak. Gain: possibly the half-open mouth and fewer chin-led mouth shapes; cost: small; risk: misaligned paste on moving heads.
4. **Audio window shift** of -2/-1/+1/+2 whisper tokens (+-20/40 ms), keeping the original audio in the mux; also PE on/off. Gain: remove +1 frame offset, maybe sync; cost: few lines; risk: none.
5. **Silence handling** (section 3 row 1). Gain: biggest for "half-open on silence"; cost: moderate; risk: pops at boundaries, cross-fade 3-4 frames.
6. **Check source fps = 25 exactly** (29.97 -> int 29 breaks the 2.0 multiplier). Gain: avoids slow drift; cost: 0.
7. **Whisper in fp32, rest fp16** (39 M params). Gain: unknown, small; cost: trivial; risk: none.
8. **Face scale/interp**: downscale source so face box ~256-320 px; upsample generated crop with Lanczos/cubic (code uses default bilinear `cv2.resize` at ~218). Gain: less blur/teeth merging; cost: low; risk: less final resolution.

## 5. Things in the code that could explain the +1 frame offset and the half-open mouth
Offset (none is a proven cause):
- Window convention: window centred 20 ms after frame start; SyncNet scorers use their own window conventions (Wav2Lip-style 5 frames/16 mel steps vs LatentSync 16 frames), so a constant +-1 frame is within convention noise [guess]. Decisive check: score the untouched source clip + its real audio with the same scorer; if it also reads about +1, it is the scorer.
- MuseTalk's sync loss used the LatentSync SyncNet (offset convention baked into the model) [train.py ~219-252, paper]; Chung's scorer may disagree by a frame [guess].
- fp16/int rounding of fps and `floor` frame/audio counts [audio_processor.py ~61-64]; ffmpeg AAC re-encode adds ~1024 samples (about 21-23 ms) delay unless the player honours the edit list [inference.py ~235; guess].
Half-open mouth:
- Training distribution: speakers hold prior mouth shape in pauses; L1-regression to the median state is slightly open [issue #32 for the first; second is guess].
- Reference = current frame (mouth visible, same margin): copy shortcut never trained against [#200, #137, paper DMS].
- Chin-dependent crop scale and Whisper zero/digital-silence tokens outside training distribution (zero-padded edge tokens, TTS silence with no room noise) [code; guess].
- fp16 Whisper features drift [guess].
