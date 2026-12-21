# E4 - Open-source real-time / offline digital-human stacks: how they get speed

Date 2026-12-21. Read-only desk research; nothing was run or installed. Tags: [read code: file] [read page] [read issue #N] [abstract only] [inference]. "Not found" means I looked and the source did not say. Hardware is given wherever the source gave it. Several figures are the authors' own claims, not independently measured.

## 1. Key finding in one paragraph

The "real-time" stacks (LiveTalking, MuseTalk realtime_inference, Ultralight, Ditto) get speed from a split: everything that depends on the person (face boxes, landmarks, VAE latents, blend masks, even the full frames) is computed once and stored, and the per-frame GPU work is a single small network call. In their MuseTalk path the only per-frame GPU models are UNet + VAE decoder [read code: MuseTalk scripts/realtime_inference.py docstring "only the UNet and the VAE decoder are involved"]. Our pipeline adds a third per-frame model, DWPose on the generated crop, inside the paste step (see section 5). That is the main difference I can see, and I think it explains much of our 14 s [inference, needs profiling].

## 2. Per-project notes

**MuseTalk 1.5, realtime_inference.py (the reference design)**
- Paradigm: one-step latent inpainting in the SD VAE space, 256x256 face crop, Whisper-tiny audio, UNet cross-attention [read page: README + arXiv 2410.10122v3]. Licence: code MIT; the README says to confirm commercial use of the 1.5 weights with the HDTF maintainers [read page].
- Claimed speed: "30fps+ on a Tesla V100", with data preloaded (paper: 30 FPS at 256x256, only speed number given) [read page]. Gradio demo on a 4 GB RTX 3050 Ti Laptop in fp16: 8 s video took about 5 min [read page].
- Avatar bank, per avatar on disk: `full_imgs/` (PNG frames), `coords.pkl` (face boxes), `latents.pt` (VAE latents of crops), `mask/` (blend masks), `mask_coords.pkl` (mask crop boxes), JSON (bbox_shift, version). Landmarks are NOT saved on their own, only boxes and masks [read code: realtime_inference.py]. Frames, coords and latents are stored as forward + reversed ("ping-pong") so the loop is seamless. v1.5 uses `extra_margin=10`, `parsing_mode='jaw'`.
- Per batch (default batch_size 20, fp16 for pe/VAE/UNet): positional encoding, one UNet call at timestep 0, `vae.decode_latents`. Results go to a `queue.Queue`; a second thread resizes and blends with the cached mask and writes PNGs. `--skip_save_images` exists to separate inference speed from disk I/O [read code].
- Blend: `get_image_blending` = PIL, whole-frame BGR to RGB flip, crop around face, paste generated face, `body.paste(face_large, crop_box, mask)`, convert back. Full-frame conversions every frame [read code: musetalk/utils/blending.py]. The mask comes from face parsing: lower half kept (upper_boundary_ratio 0.5), blurred with a kernel of about 0.1 x crop size. This is a whole-lower-face blend, not mouth-only. The paper says the same: lower half of face kept, nose excluded, Gaussian-blurred boundary, mask precomputed [read page].
- Encode: two `os.system` ffmpeg calls: PNG sequence to libx264 CRF 18 yuv420p, then mux audio [read code]. So the official script is also not an efficient encoder path.
- Known quality problems from the README: face region only 256x256 (suggests GFPGAN-style SR), moustache/lip shape/colour not preserved, jitter from single-frame generation [read page].

**LiveTalking (lipku/LiveTalking), Apache-2.0 [read page]**
- Modes: musetalk, wav2lip (256), ultralight; ernerf listed. WebRTC / RTMP / virtual-camera output.
- README FPS (own claims): wav2lip256 60 fps RTX 3060, 120 fps RTX 3080Ti; musetalk 42 fps 3080Ti, 45 fps 3090, 72 fps 4090. Real-time needs both `inferfps` and `finalfps` >= 25. Recommended GPU: musetalk 3080Ti or better [read page]. VRAM: not found for open version (commercial "EchoHead" claims about 1 GB; not open).
- Per avatar loaded once: latents.pt, coords.pkl, full_imgs, mask, mask_coords [read code: avatars/musetalk_avatar.py]. Models loaded once and shared; a warm-up pass runs dummy tensors [read code].
- Per frame: render loop with three stages joined by queues: ASR/feature thread, inference thread, frame-processing thread (`res_frame_queue = Queue(batch_size*2)`) [read code: avatars/base_avatar.py]. 20 ms audio chunks, two per 25 fps frame. Silent audio chunks skip the model entirely and show an idle frame (cheap path). Inference fps is logged every 100 frames.
- Blend: musetalk = cached mask via `get_image_blending` (lower-face); wav2lip = plain rectangle overwrite `combine_frame[y1:y2,x1:x2] = res_frame`, no mask, no fp16 [read code: wav2lip_avatar.py]; ultralight = whole 160x160 inner crop overwritten, no mask [read code: ultralight_avatar.py].
- Audio: Whisper-tiny features (musetalk), HuBERT with chunk reshaping (ultralight) [read code]. Landmark/face stack at avatar build time: not found (only that precomputed coords are loaded; face detection is not run per frame).
- Issues: not examined (README lists none). Terms: videos on some platforms must carry a LiveTalking watermark [read page].

**Duix.Avatar / HeyGem** [read page: README, LICENSE, issues list]
- Offline, Docker-based (WSL on Windows), three services: ASR (fun-asr), TTS (fish-speech based), video synthesis. Recommended: i5-13400F, 32 GB RAM, RTX 4070; about 70 GB of model downloads; needs an NVIDIA GPU. A third-party guide says 12 GB-class card; a snippet says 8 GB; the README gives no VRAM figure. No speed numbers in the README.
- Video model: not stated in the README. Issue #628 mentions "DINetV1 personal weight-training" for the 50-series image, and a Linux port uses SCRFD ONNX face detection plus modules named landmark2face, xseg, wenet [read issue #628 title; read page HeyGem-Linux-Python-Hack]. Inference: it is probably DINet-based (deformation + inpainting of the lower face) [inference]. Wenet audio.
- Known problems seen: Blackwell GPU kernel error (#624), connection errors (#598), audio noise (#617). Nothing on mouth quality found in the first issue page.
- Licence: README table says free local commercial use, over 100,000 users or USD 10 M revenue needs a licence; the LICENSE file text I read says commercial licence needed above 1,000 monthly active users, plus "Built with DUIX.COM" attribution and a model-naming rule. These disagree; treat as restrictive and not for us to build on [read page].
- Duix.Mobile: on-device SDK for Android/iOS, claims under 120 ms response latency on a Snapdragon 8 Gen 2 (repo About says under 1.5 s); no fps, no model description, weights open-source status unclear, licence not read [read page].

**Ditto-TalkingHead (antgroup), Apache-2.0 [read page]**
- Paradigm: not a paste-back. HuBERT audio, motion diffusion transformer (10 steps), LivePortrait-style warp/decoder rendering at 512x512 [abstract/paper]. TensorRT engines for the DiT and renderer; prebuilt engines for Ampere+, ONNX-to-TRT script for other GPUs; tested on an A100, TensorRT 8.6.1 [read page].
- Paper numbers on one A100: Audio2Feat 23 ms, DiT 62 ms, face rendering 15 ms per step; RTF 0.635 offline / 0.895 online; first-frame delay about 385 ms. In the paper's own table MuseTalk RTF is 2.248 (their setup, not ours) [read page: arXiv 2411.19509 HTML]. VRAM not stated. Per-source features are extracted once and reused.
- Relevance: the renderer is 15 ms/frame at 512 px thanks to TensorRT. The Turing 2080 Super cannot use the prebuilt Ampere+ engines; we would have to convert ourselves [inference].

**Ultralight-Digital-Human (anliyuan), Apache-2.0 [read page]**
- Tiny per-person model (one trained per person, 3-5 min of video). Author says under 10 ms per frame audio+video on a 2080-class GPU after ONNX; iOS real-time with an unreleased C++ port. Audio: WeNet (20 fps video) or HuBERT (25 fps). Streaming code is incomplete. Quality not compared with MuseTalk.

**Wav2Lip family**
- Wav2Lip: non-commercial only (LRS2) [read page]. 96 px model blur is the usual complaint (new checkpoints mentioned at 192x288 in README).
- Easy-Wav2Lip (archived, licence not stated): caches face tracking per video (rerun 25 s vs 56 s first run on a Colab T4, 9 s 720p 60 fps clip; original Wav2Lip 6 min 53 s); "Improved" mode pastes with a feathered mouth-area mask (size and feather settable, optional per-frame `mouth_tracking`); "Enhanced" adds GFPGAN [read page]. Known: missing teeth, `nosmooth` twitching, mouth offset on fast motion.
- Mozer/wav2lip: caching "2x" (hardware not given); instant-high/wav2lip-onnx-HQ: ONNX models for detection, alignment, parsing, enhancer; no fps given; licence not stated [read page].
- OpenVINO notebook gives a CPU path [search result only].

**Heavy diffusion models (not real-time)**
- EchoMimic V3 (Apache-2.0): 1.3B, 12 GB VRAM claimed, 5 steps for talking head, Flash variant 8 steps up to 768x768; no real-time claim, time per clip not stated [read page]. A "quantised" Windows package exists, quantisation type not stated.
- FantasyTalking (Apache-2.0): Wan2.1 14B base; 40 GB bf16, 20 GB or 5 GB with parameter offload, 15.5 / 32.8 / 42.6 s per denoising step on one A100 at 512x512, 81 frames [read page]. Not usable on 8 GB in practice.
- Hallo2 (MIT, CodeFormer part under S-Lab): no VRAM or speed stated; inference acceleration "TBD" [read page]. No real-time variant found for Hallo/EchoMimic.
- SadTalker (Apache-2.0 per README): 3DMM motion + render, optional GFPGAN; no speed or VRAM stated. Real3D-Portrait (MIT) and MimicTalk (MIT): NeRF/triplane family; MimicTalk fine-tune about 10 min / 2000 steps, 8 GB at batch 1, 15 GB at batch 2; inference speed not found [read page].

**Browser / phone**
- Avatar Forcing ONNX/WebGPU (HF WeReCooking): 512x512 encoder once per portrait, decoder one frame per call, fp16 with warp kept fp32; speed NOT measured by the author; CC BY-NC 4.0 [read page]. Wav2Lip ONNX with CPU Haar detection exists as a HF Space [search result]. No WebGL/WASM MuseTalk found.

## 3. Engineering tricks worth copying (with source)

1. Avatar bank on disk (boxes, latents, masks, frames) - we already have a cache for boxes/landmarks/latents. [MuseTalk, LiveTalking]
2. Warm server: models loaded once, one warm-up pass. Our 10 s load vanishes. [LiveTalking; herehere14 fork "Warm Server" claims about 0.8 s start, unverified]
3. Producer/consumer threads so GPU inference and CPU paste/encode overlap. [MuseTalk realtime, LiveTalking three queues]
4. Skip the network entirely on silence (silent chunks show the original frame). [LiveTalking] Useful for pauses in our clips: frames with no speech need no UNet and no paste.
5. Precomputed masks, so no model runs at paste time. [MuseTalk, LiveTalking]
6. fp16 for all three nets (UNet, VAE, Whisper) [MuseTalk realtime]. We already do. torch.compile/TF32 claims for MuseTalk come from an unnamed third-party write-up (51 to 210 fps) that I could not verify; treat as a lead only. An MLX port reports about 34 faces/s at batch 8 on Apple silicon, peak about 7 GB [read page].
7. TensorRT for renderer and generator nets [Ditto]. Paper shows 15 ms per 512 px frame on an A100.
8. Feathered mouth-area mask with optional per-frame mouth tracking [Easy-Wav2Lip "Improved"] - the only project besides ours I found that restricts the blend to the mouth.
9. Cache face tracking per video [Easy-Wav2Lip, Mozer fork].
10. Stream stitching with `ffmpeg -f concat -c copy` for multi-segment output [herehere14 fork, README only].

## 4. Blend method across projects

- Mouth-only / tight: ours; Easy-Wav2Lip Improved (feathered mouth-area mask).
- Lower-face mask from face parsing: MuseTalk official and LiveTalking-musetalk.
- Whole rectangle overwrite, no mask: LiveTalking wav2lip and ultralight, plain Wav2Lip.
- Full-face re-render (no paste problem, but different identity risk): Ditto, SadTalker, Real3D, MimicTalk, diffusion models.
- HeyGem/DINet: inpaints lower face in the crop; blend method not found.

## 5. Why is our paste + encode 14 s for 137 frames (about 102 ms/frame)?

From `harness/product/tight_fast.py` (our own file, read only):
1. Per frame, `tight()` calls `inference_topdown(pre.model, ...)` on the generated 256 px crop to get mouth landmarks. That is a full mmpose DWPose forward (image transforms on CPU, one GPU call, post-processing), one image at a time, in fp32 by default. No other project I read does a model call at paste time. Probably the largest item [inference; not measured].
2. Per frame: `ori.copy()` (1080p, 6.2 MB), `np.ascontiguousarray(...).tobytes()` (another 6.2 MB copy), then writing about 850 MB over the pipe in total. Several ms each, small compared with item 1 but not zero.
3. ffmpeg libx264 at 1080p, CRF 18, default preset (medium). On a laptop CPU, plausibly 2-5 s for 137 frames on its own, and it competes for CPU with the Python loop (and the laptop throttles) [inference].
4. No overlap: all 137 UNet results are collected first (`res_list`), so the GPU is idle during the 14 s, and the CPU is idle during the 10.8 s. The upstream scripts and LiveTalking pipeline these stages with queues.
5. The mux (3 s) is a separate pass; audio features (4 s) and model load (10 s) are serial.

What they do instead: no per-frame landmark model (mask precomputed), only small-region blending (ours already does), threaded pipeline, persistent process (no load), and in real-time modes no file encode at all (WebRTC/RTMP push, or `--skip_save_images`). Serial sum for us: 10 + 4 + 10.8 + 14 + 3 = 41.8 s, matches the 43 s, so nothing overlaps today.

A 10-minute profile settles item 1 vs 3: run `tight()` alone with the encoder replaced by a null writer, then run ffmpeg alone on a saved raw/PNG sequence.

## 6. Summary table

| Project | Open? | Licence | Needs GPU? | VRAM | Per-frame ms (source, hardware) | What to copy |
|---|---|---|---|---|---|---|
| MuseTalk realtime | yes | code MIT; weights note HDTF | yes | not stated (4 GB laptop works, slow) | <=33 (30 fps V100, authors) | avatar bank, queue thread, skip silence |
| LiveTalking | yes | Apache-2.0 + watermark rule | yes | not stated | 24 (42 fps, 3080Ti); 14 (72 fps, 4090); wav2lip256 8 (3080Ti) | 3-queue pipeline, warm-up, silence skip |
| Duix.Avatar/HeyGem | partly | custom community licence, MAU limit | yes (Docker, WSL) | not stated (guides: 8-12 GB) | not found | nothing; closed docker, restrictive terms |
| Duix.Mobile | SDK yes, weights unclear | not read | phone SoC | n/a | "<120 ms" latency claim, Snapdragon 8 Gen 2 | none verifiable |
| Ditto | yes | Apache-2.0 | yes (TensorRT) | not stated | about 25 (RTF 0.635 x 40 ms, A100); render 15 ms | TensorRT for renderer; precompute source features |
| Ultralight-Digital-Human | yes | Apache-2.0 | optional | small | under 10 ms (2080-class, ONNX, author) | tiny per-person model idea |
| Easy-Wav2Lip | yes (archived) | not stated | yes | not stated | 9 s clip 25 s rerun (T4) | tracking cache, feathered mouth mask |
| Wav2Lip / Mozer fork | yes | non-commercial | yes/CPU | not stated | not found | face-track cache |
| wav2lip-onnx-HQ | yes | not stated | CPU or GPU | 6 GB (3060, all enhancers) | not found | ONNX path |
| EchoMimic V3 | yes | Apache-2.0 | yes | 12 GB claimed | not stated; 5-8 steps | none for speed on 8 GB |
| FantasyTalking | yes | Apache-2.0 | yes | 5-40 GB | 15-43 s per step (A100) | none |
| Hallo2 | yes | MIT (+S-Lab part) | yes | not stated | not stated | none |
| SadTalker | yes | Apache-2.0 per README | yes | not stated | not stated | none |
| Real3D / MimicTalk | yes | MIT | yes | 8 GB (MimicTalk finetune) | not found | none |
| Avatar Forcing ONNX WebGPU | weights NC | CC BY-NC 4.0 | browser GPU | n/a | not measured | per-portrait encoder cached once |

## 7. Ranked experiment list (gain / effort / risk)

1. Profile the paste step (cProfile or the split above). Gain: tells us where 14 s goes. Effort: under 1 h. Risk: none.
2. Overlap paste+encode with UNet via a producer-consumer thread (bounded queue, like LiveTalking). Gain: up to about 10 s of 43. Effort: 2-3 h. Risk: low (pixel-identical output is checkable; GIL and shared-GPU contention if DWPose stays).
3. Warm server (persistent process, models loaded, one warm-up). Gain: about 10 s load plus first-call overhead. Effort: 3-4 h. Risk: low; leaks/VRAM growth must be watched.
4. Remove or batch the per-frame DWPose on the generated crop (batch 8 per UNet batch, or replace with a mask from real-mouth landmarks plus a pixel-difference mask of generated vs original crop). Gain: possibly 5-8 s [inference]. Effort: 3 h. Risk: medium - mask changes alter the look we picked by eye; needs the pre-registered A/B from docs/RESEARCH_RULES.md.
5. Encoder: x264 `-preset veryfast`/`faster` and `-threads`, or NVENC (`h264_nvenc` on Turing). Gain: 1-4 s. Effort: 1 h. Risk: bitrate/quality at same CRF-equivalent; compare SSIM/eye since clients are picky.
6. Start Whisper features and frame reading in a thread while models load; skip UNet/VAE/paste for silent frames. Gain: about 4 s, plus more on pauses. Effort: 2 h. Risk: low (silent-frame handling must keep mouth closed).
7. Generator speed: larger batch (our peak GPU memory is 2-3 GB for LatentSync; check for MuseTalk), `cudnn.benchmark`, channels_last, torch.compile; then TensorRT/ONNX for VAE decode and UNet. Gain: 10.8 s to maybe 6-8 s (unverified; third-party claims much larger). Effort: 1 day for TensorRT. Risk: medium (Turing: fp16 only; no ready engines; output drift must be checked against fp16 baseline).
8. First-time face prep (60 s): drop the per-frame S3FD call when the landmark box is valid, detect every Nth frame and interpolate, batch DWPose. Gain: 60 s to about 25 s one-time per face (guess). Effort: 3 h. Risk: low-medium (box jitter; check landmarks on fast head motion).

Not worth the time: moving to Ditto/diffusion models for speed (no 8 GB-friendly numbers found; Ditto needs TRT engines we would build ourselves), HeyGem (restrictive licence, closed model, no numbers).

## 8. Not found / caveats

- No VRAM or per-frame numbers for Duix, Hallo2, SadTalker, Real3D, wav2lip-onnx-HQ.
- LiveTalking issues, MuseTalk TensorRT/ONNX issue: not found (search returned none; I did not read the issue trackers in depth).
- LiveTalking per-avatar build code and the ASR/streamout internals were not read; "musetalk_avatar.py" was summarised by the fetch tool from the file, and I trust it only for what is quoted.
- All README FPS figures are the authors' claims; none match our hardware (RTX 2080 Super, Turing, no bf16).
