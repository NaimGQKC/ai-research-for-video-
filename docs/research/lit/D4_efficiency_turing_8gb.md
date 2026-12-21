# D4 - Efficiency research: MuseTalk-style pipeline on Turing 8 GB, Windows

Date 2026-12-21. Tags: [read page] = I fetched and read the page; [abstract only] = only abstract/search snippet; [inference] = my reasoning, not a source claim; "not found" = looked, absent. No numbers invented; nothing was run.

## 0. Key framing
- MuseTalk is ONE step, runs UNet + VAE decode only per frame; face detection, parsing, VAE-encode are meant to be precomputed. Official 30 FPS claim: "256x256 on a V100 with preloaded data"; batch size and what is included in the timing: not found [read page, arXiv 2410.10122v3]. Our 137 frames in 10.8 s (about 12.7 fps) is not comparable to that claim.
- Official README speed levers [read page, github.com/TMElyralab/MuseTalk]: `realtime_inference` with `preparation=False` (reuse avatar), `--skip_save_images`, 25 fps input, `--use_float16` (README says removing it improves quality but costs VRAM/time). A 4 GB laptop GPU in fp16 did an 8 s video in about 5 min (README).
- The README mirror reports an RTX 5090 table [read page, HF mirror marcosremar2/MuseTalk1.5]: FP32 19.56 ms (batch 1) / 39.04 ms (batch 8); FP16 19.61 / 20.28 ms; "optimized" 4.75 / 13.94 ms. The optimisations are FP16 VAE+UNet, TF32 matmul and torch.compile max-autotune. TF32 does not exist on Turing, so only the fp16 + compile part transfers. Batch 1 fp32=fp16 time suggests launch-overhead-bound at small batch (my [inference]) -> CUDA graphs/compile help most there.
- 256x256 face crop => latent 32x32: attention is tiny, so attention kernels (xformers/SDPA) probably give little; conv/VAE dominate [inference]. Profile before anything (torch.profiler, one batch).

## 1. torch.compile / CUDA graphs / channels_last / SDPA / xformers
- Diffusers docs [read page]: SDPA is on by default (PyTorch >= 2); channels_last + torch.compile(mode="max-autotune") on UNet and VAE decode is the recommended recipe; first call is slow; changing shape recompiles; use `fullgraph=True`. No Turing/Windows numbers given. Blog [read page]: compile gave 1.5x on Flux DiT on H100; not transferable to a 32x32-latent UNet.
- Windows+Turing is the weak spot. Inductor needs Triton. Official Triton dropped Turing (sm75) after 3.2; community `triton-windows` supports Turing up to Triton 3.2 (pairs with PyTorch 2.6); bf16 not supported on Turing; the repo was archived 2026-02-18 and moved to triton-lang/triton-windows [read page, github.com/woct0rdho/triton-windows]. So: pin PyTorch 2.6 + triton-windows 3.2 (our env is torch 2.0/cu118 per CLAUDE.md, so this means a SECOND env, not an upgrade of MuseTalk's). Long-path setting needed. Expected gain: unknown for our model; plausible 1.2-1.6x on UNet, [inference].
- Cheaper alternatives needing no Triton: `torch.backends.cudnn.benchmark=True`, channels_last, manual CUDA-graph capture of fixed batch (our shapes are fixed: batch 8, 32x32) - [inference], no source on Turing numbers.
- xformers: Windows wheels exist from PyTorch's index; whether they include Turing kernels: not confirmed [search snippet]. PyTorch SDPA mem-efficient backend is the safer choice; verify with `sdpa_kernel(SDPBackend.EFFICIENT_ATTENTION)` which raises if unsupported (documented in tutorial snippet). FlashAttention in PyTorch SDPA: sm80+ requirement not confirmed from a primary source here; treat as probably unavailable on Turing [inference].

## 2. TensorRT / ONNX Runtime / DirectML
- TensorRT itself supports compute capability 7.5+ (Turing oldest) and Windows 10/11 x64 [read page, NVIDIA TRT support matrix, current 11.5 docs]. FP16 on Turing tensor cores is fine.
- ORT TensorRT EP [read page]: needs matching TRT/CUDA (ORT 1.22: TRT 10.9, CUDA 12 only); `trt_fp16_enable`; `trt_engine_cache_enable`; engines not portable across devices/versions; first run very long (SD UNet session creation example: about 384 s uncached, 42 s timing cache, 9 s engine cache); `trt_engine_hw_compatible` is Ampere+ only (no use for us); no Windows-specific section. Use fixed shapes (batch 8, 32x32) - the easiest case.
- Speedups: NVIDIA reports TensorRT 1.7x over BF16 PyTorch for SD3.5 Medium and a 2080 Ti was among GPUs in an older SD1.5 TensorRT post ("up to 70%") [search snippets only; not a 2080S number]. For a UNet that is partly launch-bound at small batch, I expect 1.3-2x [inference]. Pitfalls: ONNX export of whisper-style cross-attention is fine; DWPose/mmpose already ONNX; engine build time; fp16 VAE overflow (keep checking output).
- DirectML: ORT docs say sustained engineering, new work moved to Windows ML [read page snippets]; only helps if CUDA path unavailable. Not worth it here. No DirectML-vs-CUDA SD benchmark found.

## 3. Caching/skipping (DeepCache, TeaCache, ToMe)
- DeepCache: reuses high-level UNet features between ADJACENT denoising steps; 2.3x on SD1.5 [abstract]. TeaCache: decides reuse via timestep-embedding change across steps [abstract]. Both need multiple steps. MuseTalk has ONE step => not applicable [inference; a 2026 paper notes caching degrades further on step-distilled models, DisCa arXiv 2602.05449, snippet only].
- Possible analogue: cache across FRAMES (reuse deep UNet features when the mouth barely moves) - speculative, no source, quality risk on exactly the mouth detail we care about. Low priority.
- ToMe-SD [abstract]: up to 60% fewer tokens, up to 2x faster, up to 5.6x less memory - on large images where attention dominates. At 32x32 latents gain is likely small [inference] and merging can blur detail. Skip.

## 4. TAESD for the VAE
- TAESD: decoder 1.22M params vs 49.49M for SD VAE decoder; encoder 1.22M vs 34.16M; "fudges fine details"; "High-quality details: No"; timing numbers not found (screenshot only) [read page, taesd README]. Video note: results "will flicker a bit"; separate TAESDV exists for SD1/SD2/SVD [read page].
- Compatibility: sd-vae-ft-mse finetuned only the decoder, encoder unchanged, advertised drop-in for kl-f8 latents [read page, HF model card]. TAESD targets SD1/2 latents, so it should accept MuseTalk's UNet output [inference]. MuseTalk's UNet was trained on SD-VAE-encoded latents; replacing only the DECODER is the safe variant; replacing the encoder changes the UNet's input and is riskier [inference]. diffusers `AutoencoderTiny` has scaling_factor 1.0 vs 0.18215 for SD VAE - scale handling must be checked [read page + inference].
- Quality risk is the big one: our open problem is mouth blur/teeth; a tiny decoder fudging fine detail attacks that directly. Test it as a mouth-crop metric A/B (sharpness, SyncNet) before adopting. Potential gain: VAE decode could be a large share of the 10.8 s [inference - profile!].

## 5. Quantisation on Turing
- Turing has int8 tensor cores, no fp8, no bf16 tensor cores. bitsandbytes LLM.int8 requires compute capability 7.5+ and has Windows builds in recent docs [read page snippets]; it targets linear layers of transformers; a conv-heavy UNet gets little; speed often SLOWER than fp16 (LLM.int8 overhead - general knowledge, not verified here).
- torchao int8 dynamic-activation: documented in diffusers; hardware requirement for Turing: not found. Needs compile for speed [diffusers docs].
- Q-Diffusion [abstract]: W4A8 PTQ with FID +0.39-2.34 on unconditional models; 4-bit weights for SD. Weights-only 4 bit saves memory, not speed. SVDQuant [abstract]: W4A4 INT4 on laptop 4090 (Ada) with 3.0x over W4A16; Turing support: not found.
- Prior art on talking faces: Wav2Lip compression paper [abstract, arXiv 2304.00471]: removed residual blocks + narrower channels, distillation without GAN, FP16 for sensitive layers + INT8 for rest because full INT8 "severely" dropped quality; 28x fewer params/MACs, up to 19x on edge GPUs.
- Our need is speed not memory (7.4 GB peak is mostly batch 8 + fp16 decode, not weights). Quantisation = low priority. Lower batch or tiled VAE decode already cuts VRAM.

## 6. Cheaper face stack
- Per-frame DWPose + S3FD at 1080p costs 53 s on a new 137-frame video (about 0.39 s/frame) [your measurement]. Biggest first-run cost.
- SCRFD (InsightFace): 0.5 GF variant 3.6 ms, 2.5 GF 4.2 ms, 34 GF 11.7 ms at VGA [search summary of README, GPU unspecified in what I read]. RTMPose-m: 90+ FPS on an i7-11700 CPU, 430+ FPS on GTX 1660 Ti TensorRT FP16 [read page, arXiv abstract]; RTMPose is the family DWPose is built on [inference - DWPose uses RTMPose-style heads]. MediaPipe Face Landmarker: 478 landmarks, VIDEO mode has tracking with temporal smoothing for numFaces=1; latency numbers not found [read page].
- Strategy [inference]: (a) detect once per N frames or on a downscaled frame (a 1080p talking head moves slowly), (b) track with box propagation, (c) smooth landmarks (One-Euro or Savitzky-Golay; also helps MuseTalk jitter), (d) run on GPU via onnxruntime-gpu or on CPU threads in parallel with GPU UNet. MuseTalk needs specific landmark semantics (its bbox/crop rule); swapping detector changes the crop => must keep crop identical or re-validate.
- Already cached per person (your fast pipeline) - so this only affects new-video latency, not repeat jobs.

## 7. Video I/O
- RTX 2080 SUPER: NVENC 7th gen, 1 chip, 12 sessions; H.264 and HEVC (incl. B-frames, 4:4:4), no AV1 encode or decode [read page, NVIDIA support matrix]. NVDEC 4th gen shown for other RTX 20 cards (2080S row absent) [read page]. So `h264_nvenc`/`hevc_nvenc` and `-hwaccel cuda` decode work; quality per bit below x264 slow presets (general knowledge) - check for blur on the mouth.
- Pipe raw frames (`-f rawvideo -pix_fmt bgr24 -`) straight into ffmpeg, mux audio in the same call (saves the 3 s mux), avoid writing PNGs (README itself flags image saving as a bottleneck). All [inference] except README note.

## 8. CPU / mobile ports
- Wav2Lip: an ONNX CPU Space exists (wav2lip_gan.onnx) with no speed shown; a paper claims TensorRT FP16 gives 4.7x on Wav2Lip (4.50 -> 0.96 ms) [search snippet; PDF unreadable to me, so unverified]. NCNN/CoreML ports: not found. MuseTalk TensorRT/ONNX/CoreML ports: not found (searched). Ampixa "talkinghead" (a different model) claims about 25 fps on a 3050 Ti laptop with TensorRT [snippet, unverified].
- Implication: no ready-made port to copy; we would be first for MuseTalk.

## 9. Real-time claims
- 30 FPS+ on V100 at 256x256, preloaded data, batch size undisclosed [read page]. Likely excludes detection/paste/encode. Treat it as UNet+VAE throughput at some batch. Our 12.7 fps UNet+VAE on a 2080S is plausible for hardware roughly 2-3x slower than V100 fp16 [inference; V100 has stronger fp16 tensor throughput].

## 10. Distillation / pruning
- BK-SDM [abstract/snippets]: remove residual+attention blocks, feature-level KD; Base 0.76B, Small 0.66B, Tiny 0.50B params; about 36% fewer params/latency for Small; trained with 0.22M pairs on one A100. Training-free block removal does not work well because of skip connections. Wav2Lip compression (above) is the talking-face precedent.
- For us: needs a few GPU-days of KD and we have an 8 GB laptop; the audio/mouth quality is the project's weak point, so risky. Training-free alternative: just test dropping the first/last attention blocks and measure SyncNet/sharpness - cheap to try, expected to degrade [inference].

## Ranked experiment list
| # | Experiment | Expected gain | Effort | Risk | Quality risk |
|---|---|---|---|---|---|
| 1 | Profile one batch (torch.profiler): UNet vs VAE vs copies | tells where the 10.8 s goes | 1 h | none | none |
| 2 | Raw-frame pipe to ffmpeg, audio muxed in one call, NVENC vs x264 comparison | -3 s mux, part of 14 s paste/encode; frees CPU | 3 h | low | NVENC blur - A/B |
| 3 | ROI-only paste on GPU/uint8, overlap CPU paste with GPU UNet (thread/queue) | 14 s -> maybe 6-8 s [estimate] | 4 h | low | none |
| 4 | Keep model loaded (warm server), preload Whisper/VAE/UNet | -10 s load per job | 2 h | low | none |
| 5 | cudnn.benchmark + channels_last + fixed-shape CUDA graph on UNet and VAE decode | 1.1-1.5x on 10.8 s [estimate] | 3 h | low | none (bitwise-similar) |
| 6 | Landmark cost: detect every N frames + track + smoothing; GPU ORT or parallel CPU | 53 s -> maybe 10-20 s on new video [estimate] | 1 day | medium (crop shifts) | jitter if tracking poor |
| 7 | TAESD decoder only, mouth-crop A/B | VAE decode share cut by 5-10x of its time; VRAM down | 3 h | medium | HIGH on mouth detail; test first |
| 8 | torch.compile in separate env (torch 2.6 + triton-windows 3.2) | 1.2-1.6x UNet/VAE [estimate] | 1 day | medium (Windows/Triton fragility) | none |
| 9 | ORT-TensorRT FP16 engine for UNet (fixed batch 8) | 1.3-2x UNet [estimate] | 1-2 days | medium-high (export, engine build) | fp16 overflow check |
| 10 | Batch 4 vs 8 sweep + BK-SDM-style block drop (training-free test) | VRAM 7.4 -> <5 GB; speed ?| 3 h | low | block-drop likely lossy |

Not worth doing: DeepCache/TeaCache/ToMe (one step), int8/int4 quantisation, DirectML, CoreML/NCNN ports now.

## What would a 10 s clip cost after all of these - ESTIMATE ONLY
Scaling your 5.5 s measurements (137 frames) to about 250 frames: baseline warm about 10 load + 7 audio + 20 UNet/VAE + 25 paste/encode + 5 mux = about 67 s. After items 2-6, 8 (skip 7 unless the A/B passes): load about 0-2 s (warm), audio about 3-5 s, UNet+VAE about 11-15 s, paste+encode overlapped about 8-12 s, mux about 0 => about 25-35 s warm, i.e. roughly real-time x2.5-3.5 slower than a 10 s clip's length. First run on a new face adds landmarks and VAE-encode: about 100+ s now (53 s per 5.5 s extrapolated) -> about 20-30 s with detect-every-N+tracking. These are estimates built from your timings and uncited speedup guesses; the measured outcome of experiment 1 should replace them.
