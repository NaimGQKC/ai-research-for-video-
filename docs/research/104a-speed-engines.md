# 104a. Faster engines for the mouth network with no graphics card (29 December 2026)

Desk research. Nothing installed, downloaded or run by us. Web pages were read through a summarising tool; check a number at its link before quoting it in public.
Marks: **[M]** measured by someone else (hardware given). **[us]** measured here. **[G]** my guess or arithmetic. **(s)** seen only in a search summary.

Starting point [us, doc 103]: LatentSync 1.6, i7-10875H (8 cores, AVX2 only, no VNNI), PyTorch, 32-bit: 129.9 s per 16 frames per pass; full picture decoder 9 s a frame.
2 passes, 13 s of face: about 1.5 h of network plus 0.8 h of decoding [G].

## What to try, in order

| # | Try | Expected gain (network) [G] | Effort | Risk |
|---|---|---|---|---|
| 1 | Finish the OpenVINO processor test; measure time and memory in a **fresh process** that only loads the saved model | 1.5 to 2x | small (running) | memory: the 16-bit file probably grows to 32-bit in RAM, over 5 GB |
| 2 | Same model with 8-bit weights (NNCF, `compress_weights`, then full int8 with calibration) | memory fits; speed 1 to 1.3x more here, 1.3 to 2x more on VNNI chips | small, then medium | lips; needs a blind look |
| 3 | Same files on Intel graphics (`device="GPU"`) | Arc / Core Ultra: 5 to 9x over today; Iris Xe: 2 to 4x; old UHD: none | very small once 1 works | needs a newer laptop to test; driver differences |
| 4 | AMD Radeon graphics: export to ONNX, run with ONNX Runtime DirectML | unknown, maybe 3 to 8x on a 780M | medium to large | DirectML gets no new features; no number for this case |
| 5 | audio.cpp (ggml) with Vulkan: already runs LatentSync 1.6 | unknown | small to try | memory likely over 5 GB; face finder not for commercial use |
| - | stable-diffusion.cpp, MNN, ncnn | - | large (rewrite the network) | not worth it now |

## Settings that should make OpenVINO fastest

- Fixed shapes: `[1,13,16,64,64]`, sound `[16,50,384]`. Keep calling the network twice for guidance (with, without sound). A batch of 2 would double working memory.
- `PERFORMANCE_HINT=LATENCY`, one stream. Hyper-threading is already off by default. On mixed-core Intel chips, time "fast cores only" against "all cores" with `inference_num_threads`. ([scheduling docs](https://docs.openvino.ai/2025/openvino-workflow/running-inference/inference-devices-and-modes/cpu-device/performance-hint-and-thread-scheduling.html), s)
- Precision: on an AVX2 chip, use f32. 16-bit and bf16 give no speed there [G]. On AMD Zen 4/5 or other AVX-512 BF16 chips, time `inference_precision=bf16` against f32.
- **Memory warning.** The processor plugin turns 16-bit numbers into 32-bit ones ([CPU device docs](https://docs.openvino.ai/2025/openvino-workflow/running-inference/inference-devices-and-modes/cpu-device.html), s). 1.3 billion weights in 32-bit is about 5.1 GB before any working memory [G]. `compress_to_fp16=True` in `harness/eval/bench_ov.py` shrinks the file, probably not the RAM. A similar expansion at load time was reported and fixed for other models ([PR 32149](https://github.com/openvinotoolkit/openvino/pull/32149), s).
- `compress_weights` 8-bit covers the linear (MatMul) layers; on the processor, activations can then be quantised on the fly (`DYNAMIC_QUANTIZATION_GROUP_SIZE`, on by default, [docs](https://docs.openvino.ai/optimum_intel), s). The convolution layers probably still expand [G]. Only full int8 (weights and activations, calibrated on a few dozen real pipeline inputs) reaches about 1.3 to 1.6 GB of weights [G].
- AVX2 without VNNI can overflow in int8 and lose accuracy ([OpenVINO note](https://docs.openvino.ai/2023.3/pot_saturation_issue.html), [ONNX Runtime note](https://onnxruntime.ai/docs/performance/model-optimizations/quantization.html)). Use NNCF `overflow_fix` (ONNX Runtime: `reduce_range`). ONNX Runtime also warns int8 can be slower on old chips.
- Set `CACHE_DIR` so the model is prepared once. Convert once on a big machine and ship the result: the user's laptop should never convert.
- Our test laptop has no VNNI, so it is the **worst case** for int8. Intel 11th gen and later and AMD Zen 4 and later have it [G, from memory].
- Keep the attention as `scaled_dot_product_attention` (LatentSync already does), so OpenVINO uses its memory-saving attention kernel [G]. `bench_ov.py` switches our feed-forward chunking off, so compare memory with that in mind.

**TAESD:** MIT, decoder 1.2 million numbers against 49 million ([repo](https://github.com/madebyollin/taesd)). Convert it to OpenVINO too, f32 on the processor, a few frames at a time. Its author says it blurs fine detail: check teeth.

## (1) Measured speed-ups on processors

| What | Hardware | Result | Link |
|---|---|---|---|
| Stable Diffusion, 50 steps: PyTorch f32 / OpenVINO f32 / OpenVINO int8 | Intel Xeon Ice Lake (server, has VNNI), OpenVINO 2022.3 | 230.5 / 120 / 59 s: **1.9x and 3.9x** [M] | [Hugging Face](https://github.com/huggingface/blog/blob/main/train-optimize-sd-intel.md) |
| SD Turbo, 1 step, 512 px: PyTorch / OpenVINO / OpenVINO + TAESD | i7-12700 (desktop) | 7.8 / 5 / 1.7 s [M] (s for the first two; README copies disagree on picture size) | [FastSD CPU](https://github.com/rupeshs/fastsdcpu) (MIT) |
| SD 1.5, 20 steps: bf16 against int8 | 4th gen Xeon (AMX, not a laptop chip) | 2.74 against 2.14 s: **int8 only 1.28x over bf16** [M] | [Chang et al.](https://arxiv.org/pdf/2311.16133) |
| SD 1.x in OpenVINO, seconds per step (old 2022 versions) | Ryzen 7 4800H / i7-11800H / i7-1165G7 / i7-1280P | 4.8 / 2.9 / 7.4 / 5.45 [M] | [stable_diffusion.openvino](https://github.com/bes-dev/stable_diffusion.openvino) (Apache-2.0) |

Cross-check [G]: one of our passes is about 16 ordinary SD steps (16 frames, guidance both times) plus about 20% for the motion layers. At 2.9 to 4.8 s a step that is **55 to 90 s a pass**, against 130 s today.

Not found: any int4 computation result for a U-Net (4-bit also failed by eye here), any ONNX Runtime number for this kind of network on a laptop processor, any bf16 number on a consumer laptop.

## (2) What integrated graphics give (SD 1.5, 512 px, per step)

| Graphics | Engine | Measured | Our pass of 16 frames [G] |
|---|---|---|---|
| Arc, Core Ultra 7 155H | OpenVINO, f32 | 1.38 steps/s [M] ([Chips and Cheese](https://chipsandcheese.com/p/intel-meteor-lakes-npu)); int8 faster still | about 14 s |
| Radeon 780M | ComfyUI + ZLUDA / AMD ROCm preview | 1.11 to 1.22 / 1.25 to 2.44 steps/s [M] ([post](https://shino.dev/posts/amd-780m-therock/)) | 8 to 17 s |
| Iris Xe | - | **none found** | maybe 30 to 60 s |
| UHD (our test laptop) | - | **none found** | no better than the processor |
| Radeon 680M | - | **none found** | - |

So on a recent laptop, 13 s of face at 2 passes could take about 10 minutes of network time instead of 1.5 h [G]. None of this is measured for LatentSync. Heat over a long run is not covered. ZLUDA and ROCm preview builds are not something to ship.

## (3) Temporal layers, guidance, conversion

- LatentSync has **no true 3D operations**. Its "3D" convolutions and group norms fold the frames into the batch and run 2D ones (`latentsync/models/resnet.py`); the motion layers are ordinary attention across frames (`motion_module.py`). So any engine with 2D convolution and attention can run it. Guidance is just a second call.
- **OpenVINO** (Apache-2.0): converts straight from PyTorch; processor and Intel graphics from one file. Easiest.
- **ONNX Runtime** (MIT): export first (files over 2 GB need side files), then int8 tools and DirectML. Medium. Microsoft says DirectML is in [sustained engineering](https://learn.microsoft.com/windows/ai/directml).
- **stable-diffusion.cpp** (MIT): processor, Vulkan, SYCL ([repo](https://github.com/leejet/stable-diffusion.cpp)). Its page names no AnimateDiff-style or LatentSync support. One user reported blurry Vulkan pictures on a Radeon 890M ([issue 563](https://github.com/leejet/stable-diffusion.cpp/issues/563), s). Large job.
- **MNN** (Apache-2.0, [repo](https://github.com/alibaba/MNN)): has an SD 1.5 runtime, mostly shown on phones. No laptop numbers found. Large job.
- OpenVINO int8 convolution for constant weights exists ([release notes](https://docs.openvino.ai/2024/about-openvino/release-notes-openvino.html), s).

## (4) Proven for LatentSync itself

- **[audio.cpp](https://github.com/0xShug0/audio.cpp)**: LatentSync 1.6 in [GGUF](https://huggingface.co/audio-cpp/LatentSync-1.6-GGUF/blob/main/README.md), 8-bit linear weights, the rest 16-bit. Builds for processor and Vulkan on Windows exist; the authors call CUDA the optimised one.
  - [M] RTX 5090, 9.68 s of output, 20 steps with DeepCache: 133 s; peak 9.1 GB card memory plus 5.2 GB RAM.
  - [M] Mac M4 Pro, Metal: 264 s for one 16-frame piece at 20 steps ([PR 1001](https://github.com/0xShug0/audio.cpp/pull/1001)).
  - **No processor, Intel or AMD number.** Its `mem_saver` option and our 2 passes would lower memory; under 5 GB is unproven and I doubt it [G].
  - Licences: weights keep their own; the bundled InsightFace face models are **non-commercial**. Repository licence file not opened.
- [latentsync-mlx](https://github.com/sb1992/latentsync-mlx) (Mac only): 14 s against 32 s PyTorch per 16 frames, chip not named, default 256 px (from doc 103).
- [kingOPC/LatentSync](https://github.com/kingOPC/LatentSync): Apple graphics, not processor only (s).
- BonFrame ONNX pack: no licence, leave it.
- Not found in my searches: any OpenVINO or ONNX processor port of LatentSync, or a ComfyUI node shown working without an NVIDIA card. Absence in a short search is not proof.

## Licences for the recommended route

OpenVINO and NNCF Apache-2.0, ONNX Runtime MIT, TAESD MIT (from their repositories; NNCF and ONNX Runtime from memory, check before shipping). LatentSync 1.6 weights: openrail++, commercial use allowed with use rules (doc 103).
