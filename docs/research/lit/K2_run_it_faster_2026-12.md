# K2 - Running the same LatentSync 1.6 faster, cooler and in less memory (2026-12-25)

Desk research only. No GPU job, no install, no model download. Our code, logs and card settings were read, not changed.

**Tags.** [opened] = I opened the page or file (some long pages were read through a summarising tool, not word for word). [snippet] = only seen in a search result. [ours] = our own code or logs. [inference] = my reasoning, not measured.

## 1. Short answer

1. **Heat is the main limit, and part of that is our own guard.** It looks at the temperature only every 10 s, so each pause lasts about 10 s although the card is back at 78-80 C within 5 s.
2. **On a heat-limited laptop, doing less work helps more than doing the same work faster.** Less work means less heat, so fewer pauses. A faster engine makes the card hotter and gives part of the gain back. [inference]
3. **Four ideas need no download:** a lower clock, guidance in fewer passes, not computing the forehead, and less double work at the moving block borders.
4. **audio.cpp is not a speed-up for this laptop.** It is the best candidate for one easy app on AMD, Intel and Mac, but nobody has published LatentSync numbers for AMD or Intel.
5. **No published speed-against-watts measurement for diffusion on a laptop card was found.** We have to measure that ourselves.

## 2. What our code and logs show

- **Attention:** both attention files call PyTorch's `scaled_dot_product_attention` (`latentsync/models/attention.py` line 271, `motion_module.py` line 300). Installed: torch 2.4.1+cu121, Python 3.10. In the torch 2.4.1 source, "flash" needs compute capability 8.0 and "memory-efficient" needs 5.0 [opened, S1]. Our card is 7.5, so it should already use the memory-efficient kind. The code comment "FlashAttention-2" is not true for our card. **No quick win left there.**
- **Not installed:** xFormers, DeepCache, Triton, TensorRT. Installed but unused for the main network: onnxruntime-gpu 1.21, onnx 1.16.2.
- **Not set anywhere:** `cudnn.benchmark`, `channels_last`.
- **The start figure is optimistic.** 236 s was the mean of 4 clips. The 18 finished `p46_st10` runs in `runs/profile_v2.csv` average **263 s** (main network 197 s) and range from 204 to 323 s. Heat causes much of that spread. I keep 236 s below, as asked, but a speed test must alternate the two versions or it will measure the weather.
- **Guard** (`harness/overnight/guard.py`): polls every 10 s, freezes at 87 C, resumes at 78 C. In `gpu_track.csv`, 02:10:40 to 02:13:50 (38 samples): at least 90 % load in only 50 % of samples, 129 W and 1,485 MHz when busy, 80 W on average, mean 82 C. After a freeze the card reads 77-80 C at the first sample and about 74 C at the second.
- **The guard also freezes the processor part.** Decode time jumps in steps of ten seconds (10.3, 20.3, 30.8 s) between similar clips. That fits whole pauses landing inside it. [inference]
- **The driver protects the card too:** target 87 C, slowdown 97 C, shutdown 102 C. At 86-87 C it already lowers the clock from 1,500 to 1,380 MHz.
- **Double work:** with moving borders a 3 s clip needs 57 network blocks of 16 frames = 912 frames, where about 780 are needed. That is 14 % waste (8-10 % at 5 s, 5-6 % at 8 s). [calculated from `windows()`]
- **Unused area:** the repainted region covers rows 95-242 of 256 in `mask.png`. The top 37 % of the square is computed in every pass and then thrown away.

## 3. Candidates

Arithmetic base: 236 s = 174 s main network + 62 s rest. Savings overlap, so **do not add them up**.

### A. Lower clock instead of stop-and-go
- **Plain:** let the card run slower but without breaks.
- **Evidence:** a study on a desktop 2080 Ti (same chip generation): raising the clock from 1,350 to 2,050 MHz (+52 %) gave only 22.5-33 % more inference speed [opened, S2]. **Contradiction:** the same study says this card, unlike two others, was more energy-efficient at high clocks. So the gain is not certain.
- **Not usable as proof:** a developer's test of a 100 W cap reports lower memory temperature but no speeds, contradicts itself on the card model, and sells a tool [opened, S3].
- **Arithmetic** [inference]: 1,450 to about 1,050 MHz might cost 14-28 % speed. Running without breaks instead of 50-63 % of the time gives about 1.15-1.7 times. Main network 174 s to about 101-151 s: **saves 23-73 s**.
- **How on Windows:** `nvidia-smi -lgc 300,1050` in an administrator window; `nvidia-smi -rgc` undoes it. NVIDIA lists `-lgc` for Volta and newer and says it needs root [opened, S4]. Whether this laptop accepts it is untested.
- **Power limit (`-pl`)** is often refused on laptops: a 3060 laptop owner got "not supported in current scope" after a driver update, with no fix in the thread [opened, S5]. Our driver shows a 150 W limit with a range of 1 to 150 W, which does not prove it can be changed.
- **Other routes:** ASUS Armoury Crate is installed here and normally offers a quieter mode [inference]. MSI Afterburner is a download; one RTX 2060 laptop owner could not unlock its power slider [snippet, S6].
- **Risk:** picture none. Lowering the clock is low risk for the hardware. Real undervolting (changing the voltage curve) can crash the run, so not advised for users.
- **In the app:** needs administrator rights, so not for ordinary users. There, use short built-in pauses.
- **Effort / download:** 1 h / none, but it changes a system setting, so the owner must agree.
- **Test:** one clip, order A-B-B-A, stock against 1,200 and 1,050 MHz. Compare total time, mean watts and number of pauses.

### B. Guard that checks every 1-2 s
- **Plain:** resume as soon as the card is cool, not up to 10 s later. Limits of 87 and 78 C stay.
- **Arithmetic** [inference]: about half of each pause is spent at or below 78-80 C. Average heat output may rise a little, so I expect **0-15 % less time, up to 35 s**.
- **Risk:** none for the picture; the card is on average slightly warmer. **Effort / download:** 0.5 h / none. **Test:** same A-B-B-A.

### C. Guidance in fewer passes (P49 is already planned)
- **Plain:** skip the second network run where it adds little.
- **Evidence:** the guidance-interval paper found guidance harmful at high noise and useful in the middle, with over 20 % speed-up on SDXL [opened, S7]. **This contradicts our "early" arm**, which keeps guidance exactly in the noisy first half. Our model is different, so test rather than assume.
- **Second form:** FasterCache keeps guidance but stores the difference between the two runs and reuses it. On Open-Sora 41.3 to about 31.3 s for this part alone (the row in the table was hard to read) [opened, S8]. It was not tested on a UNet like ours.
- **Arithmetic:** no guidance -87 s; half the passes -43 s; difference recomputed every second pass about -43 s.
- **Risk:** medium for lip opening and sync. **Effort / download:** P49 is coded; `cfg_win` takes any noise range, so a **"middle" arm is only a config line**. Reuse of the difference 2-3 h / none.
- **Test:** add a "middle" arm to P49 under the same rules.

### D. Do not compute the forehead
- **Plain:** cut the top 16 of 64 rows of the compressed picture before the main network and put them back afterwards.
- **Why it may work:** those rows are replaced by the original anyway. Seven known rows stay above the repainted area. 48 rows divide cleanly through the network's three halvings, and the attention code has no fixed picture positions [ours].
- **Evidence:** cropping around the mask is described as common practice in inpainting [snippet, S9]. **Nothing found for LatentSync: this is my own idea.**
- **Arithmetic** [inference]: convolutions -25 %, largest attention layers -44 %, so about 25-35 % less main-network work: **-43 to -61 s**, plus a little in decoding and slightly less memory.
- **Risk:** medium. The model was trained on full squares; head pose or skin tone could shift, or a seam could appear.
- **Effort / download:** 2-3 h / none. **Test:** two clips, same seed, full against cropped; look at stills first, then the usual measures.

### E. Merge the short end blocks
- **Plain:** use one block of 17-24 frames at the ends instead of two overlapping blocks of 16.
- **Evidence:** the time positions allow up to 24 frames (`temporal_position_encoding_max_len: 24`) [ours]; audio.cpp also allows 1-24 [opened, S10].
- **Arithmetic:** about 12 % fewer frames at 3 s: **-20 s**. At 5-8 s only 5-8 %.
- **Risk:** low to medium (trained on 16). The longer block needs more memory. **Effort / download:** 2 h / none.

### F. DeepCache (P50)
- **Plain:** reuse the deep part of the network in every second pass.
- **Evidence on this model:** 1.89 times on an RTX 5090, 20 passes, interval 3 [opened, S11]; T4 card (same generation as ours) 0.204 to 0.386 frames/s with the sync score unchanged (7.41 and 7.44), but memory 5.46 to 7.85 GiB [opened, S12].
- **Warning:** with few passes it gains less and changes more. AnimateDiff with 8 passes: 1.34 times, similarity to the original only 0.72 SSIM; with 50 passes 1.62 times and 0.90 [opened, S13]. audio.cpp says cached passes "may change lip detail" [opened, S10].
- **Arithmetic** [inference]: 10 passes, interval 2, reused pass about a quarter of the cost: main network x 0.63 = **-65 s**.
- **Trap:** our borders move in every pass, so the stored part must be kept per frame, separately for each guidance run. The ready-made package does not do that.
- **Risk:** medium to high for lips and teeth. **Effort:** 4-6 h own code. **Download:** none if written ourselves; the package is 0.2 MB, no licence stated on PyPI.

### G. torch.compile
- **Plain:** PyTorch builds a faster version of the network for our card.
- **Evidence:** an open LatentSync request reports 200 to 100 ms per pass and decoding 250 to 110 ms, about 1 minute to compile; card not stated [opened, S14].
- **Windows in late 2026:** the helper Triton supports our generation only up to 3.2. torch 2.4 pairs with Triton 3.1 [opened, S15], so **our present torch version can stay**. Newer cards can use current versions.
- **Compile time:** compiling only the repeated blocks cuts it by up to 8-10 times [opened, S16]. The result is stored on disk and reused, but only with the same PyTorch, Triton and card [opened, S17]. **It cannot be shipped ready-made for all users.**
- **Arithmetic** [inference]: 1.2-1.5 times after heat losses = **-29 to -58 s, minus up to 60 s the first time**. Not worth it for a single first clip.
- **Risk:** picture very low; installation medium. **Effort:** 4-8 h.
- **Download:** `triton-windows 3.1.0.post17`, 32 MB, MIT. Use a copy of the environment (several GB of disk), not the working one.

### H. TensorRT
- **Plain:** NVIDIA's own engine, built once per card.
- **Evidence:** LatentSync 1.6 on an RTX 5070 Ti: 397.5 to 268.2 s (32.5 % less), 20 passes, mouth similarity 0.972 SSIM, 12.6 GB [opened, S18]. The 56 % on another clip in the same post probably includes other fixes [inference].
- **On our card:** NVIDIA says TensorRT for RTX supports our generation if built only for it, but an RTX 2060 user's engine failed to start and the thread shows no confirmed fix [opened, S19]. The version inside ONNX Runtime / Windows ML **does not support our generation**, only RTX 30 and newer [opened, S20].
- **Arithmetic:** 174 x 0.325 = **-57 s at best**; less with heat.
- **Risk:** picture low; effort high (1-3 days). **Download:** the engine; size not verified. **Verdict:** not for this laptop now; interesting later for RTX 30-50 through Windows ML.

### I. Processor work at the same time as the network
- **Plain:** paste and write one block while the card computes the next.
- **Arithmetic** [ours + inference]: aligning 4 s, sound 0.3 s, coding in 10 s, decoding 10-20 s, pasting 4-15 s, files 14 s. About 20-25 s could overlap: **-15 to -25 s**. With moving borders all frames finish together at the end, so only decode, paste and encode can run as a chain.
- **For several versions of one person:** store the coded source pictures: about -10 s from the second version on.
- **Risk:** none for the picture. **Effort / download:** 3-5 h / none.

### J. Two switches: `cudnn.benchmark` and `channels_last`
- **Plain:** let the card pick its fastest convolution, and store pictures in another order.
- **Evidence:** the diffusers guide says `channels_last` can help such networks but some models run slower, so measure first [opened, S16]. No number for our card.
- **Expected:** 0-10 %, **0-17 s** [inference]. The code reorders data around every convolution, which may eat the gain.
- **Risk:** rounding only. **Effort / download:** 0.5 h / none. **Test:** 20 network calls each way.

### K. Smaller numbers (quantisation)
- **Plain:** store weights in 8 or 4 bits.
- **Memory:** we already have 8-bit weights at 2.1-2.7 GB for LatentSync 1.5. For 1.6 the main network is 2.4 GB in 16 bit, so 8 bit could bring the 3.9 GB peak to **about 2.7-3 GB** [inference]. After that, picture coding (3.2-3.4 GB peak) becomes the limit.
- **Speed:** ours gets slower because weights are unpacked each time. audio.cpp Q8 is only 3 % faster than 16 bit on this model (133 against 137 s) [opened, S11].
- **Fast 8-bit (TensorRT):** 1.72 times on SDXL, RTX 6000 Ada, but needs calibration and the quality claim is example pictures only [opened, S21].
- **Quality:** Apple advises at least 6 bits for Stable Diffusion [opened, S22]. No measured mouth or teeth quality for a quantised LatentSync was found.
- **fp8:** no hardware support on our card [opened, S15].
- **Verdict:** use for memory on 4 GB cards, not for speed. The switch `LS_QUANT` exists. **Effort / download:** 1 h test / none.

### L. Picture coding (VAE)
- **Slicing** (one picture at a time): already on. **Tiling:** saves more memory, may leave seams; not needed at 512 px.
- **TAESD** (tiny decoder): 1.2 instead of 49.5 million numbers, but its page says it fudges fine details and flickers a bit on video [opened, S23]. Saves at most 10-20 s and hits our weak spot, teeth. **Not for final output**, possibly for a preview.
- **Half precision:** already in use here without trouble.

### M. Moving parts out of the card (offloading)
- The main network needs none of the coding model while it runs, and the reverse. Moving the 2.4 GB network out before decoding costs a few seconds and lowers only the decode peak, not the 3.9 GB peak, which is inside the network [ours: `pk_unet` 3,859 MB]. **Useful only together with 8-bit weights.**

## 4. audio.cpp in detail

- **State:** Apache-2.0 code, 5,100 stars, updated 24 December 2026. LatentSync was added in October 2026 and is marked **experimental** [opened, S10, S24]. I found no open issue about LatentSync.
- **Speed and memory, RTX 5090, 9.68 s clip, 20 passes, DeepCache on** [opened, S11]:

| File | Time | Peak on card |
|---|---|---|
| Q8/F16 (2.1 GB) | 133 s | 9.1 GB |
| F16 (2.7 GB) | 137 s | 10.0 GB |
| F32/F16 (5.4 GB) | 156 s | 15.7 GB |
| F32/F16 without DeepCache | 294 s | not given |

- **Against PyTorch:** 294 s on a 5090 is not impressive next to 398 s for plain PyTorch on the much smaller 5070 Ti [S18]. Different set-ups, so only a hint. **I expect no speed gain on our laptop.**
- **Memory saver:** frees parts between stages and runs the guidance branches one after the other, as we already do. It warns of small numerical drift and some delay. **No memory number is published for it.**
- **Mac, measured by the author (M4 Pro, 24 GB):** 16 frames with 20 passes took 264 s, about 16 s per frame [opened, S24].
- **Vulkan (AMD, Intel):** the project supports it on Windows. The LatentSync request reports checks on processor and Metal only. **Nothing published for LatentSync on Vulkan.**
- **Quality:** parts match the original almost exactly; no lip or picture score. The author saw no obvious damage from DeepCache in the frames looked at.
- **Licence trap:** the package contains InsightFace face models, **non-commercial research only** [opened, S10, S11]. That matters for a product and needs another face finder.
- **Missing for us:** moving borders, our tight mask and our paste-back are not in it.
- **Download to try:** Windows Vulkan build 92 MB, or CUDA 479 MB + 607 MB runtime; model 2.1 GB.

**stable-diffusion.cpp:** no LatentSync. It has a guide for AnimateDiff, a close relative, 16 frames at 512 px with a 2 GB limit checked on an RTX 3060 [opened, S25]. That shows the network type can run in very little memory. A port would be weeks of work.

## 5. Other computers

| Computer | Best route | What is known |
|---|---|---|
| RTX 3050/3060/4050/4060 | PyTorch as now; later torch.compile or TensorRT through Windows ML | 6 GB should fit (peak held 4.3-4.6 GB). Not tested on such a card |
| RTX 2060 | as ours | same generation, 6 GB; not tested |
| GTX 16xx | problem | many reports of black pictures in half precision [snippet, S26]; full precision roughly doubles memory, so 6 GB would be tight or too small [inference] |
| AMD / Intel on Windows | audio.cpp with Vulkan | runs on paper, **no speed or quality number exists** |
| Mac M1-M4 | MLX port `sb1992/latentsync-mlx` (Apache-2.0), or audio.cpp Metal | see below |
| No graphics card | not practical | our own test: 3 s at 5 passes took about 1 h |

**Mac numbers do not agree.** The MLX port states about 14 s per 16-frame block, 2.3 times faster than PyTorch on a Mac, and close to the original (37-41 dB) [opened, S27]. audio.cpp needs 264 s for a block. The MLX page names neither the chip nor the resolution; its default is 256 px, not our 512, and the chips may differ. **Do not quote 14 s for our quality.**

**DirectML / Windows ML:** no LatentSync port found. Windows ML could later serve RTX 30+, AMD and Intel with one file, but we would have to export the model ourselves.

## 6. iPhone

- **Speed of one 512 px picture:** iPhone 14 Pro Max 2.69 passes per second, 6-bit weights advised, app memory can exceed 2 GB [opened, S22]. iPhone 17: 13.7 s for 30 passes with guidance [opened, S28; the author's selected warm runs]. **Per pass that is no faster than the older 14 Pro Max figure.** Different model and app, so only roughly comparable.
- **Our clip** [inference]: 10 passes = about 4.6 s per frame on an iPhone 17. A 5 s clip is about 10 minutes, 8 s about 15 minutes, **without** the motion layers, picture coding or heat.
- **Memory:** developers measured about 6 GB per app on 16 Pro Max and 17 Pro Max with the special permission [snippet, S29; the page refused my request]. Our 3.9 GB would fit there, not on older phones.
- **No Core ML port of LatentSync found.** The motion layers would need rewriting. Realistically a project of weeks, later.

## 7. Order I would test in

| # | Test | Expected on 236 s | Picture risk | Hours | Download |
|---|---|---|---|---|---|
| 1 | Lower clock (A) + 1-2 s guard (B) | -23 to -73 s | none | 1.5 | none; system setting |
| 2 | Guidance: P49 plus a "middle" arm (C) | -43 to -87 s | medium | 1 | none |
| 3 | No forehead (D) | -43 to -61 s | medium | 2-3 | none |
| 4 | Work in parallel (I) + merged end blocks (E) | -15 to -45 s | none / low-medium | 5-7 | none |
| 5 | torch.compile (G) | -29 to -58 s after the first run | very low | 4-8 | 32 MB |

DeepCache comes after these: similar saving to 2 and 3, higher lip risk, more memory.

**If 1 to 4 all pass** [inference]: main network 174 x 0.75 (guidance in half the passes) x 0.70 (forehead) x 0.88 (end blocks) = 80 s; with the lower clock at 1.15-1.4 times = 57-70 s; rest 62 - 20 = 42 s. **About 100-110 s instead of 236 s.** This assumes every step passes and the gains multiply, which is optimistic.

## 8. Useless for us

- **xFormers:** same kind of attention as we already have; 89-209 MB and tied to exact torch versions.
- **SageAttention:** official versions need RTX 30 or newer; a hacked version for our generation says it still does not beat xFormers [snippet, S30].
- **bf16, TF32, fp8:** not in our card.
- **DirectML on our laptop:** no reason to expect it to beat CUDA; old project line.
- **OpenVINO, ROCm:** only for Intel / AMD, no LatentSync port found.
- **Token merging:** blurs detail, and mouth detail is our problem [inference].
- **"One Simple Trick" paper (energy-limited computing):** gains come from large language-model steps, not our network [opened, S31].

## 9. Contradictions and gaps

- Lower clocks: more speed per watt is the usual rule, but the 2080 Ti study found the opposite for that desktop card.
- Guidance: the paper says middle passes, our P49 "early" arm keeps the noisy ones.
- Mac: 14 s against 264 s per block (section 5).
- sd.cpp: the main page does not list AnimateDiff, its docs folder does.
- **Could not verify:** whether `-lgc` or `-pl` works on this laptop; any laptop speed/watt curve for diffusion; LatentSync on Vulkan; audio.cpp memory with the saver on; torch.compile speed on our generation; the size of TensorRT; Tom's Hardware's table for weaker cards (page cut off); the Apple forum page (blocked).

## 10. Sources

Opened:
- S1 torch 2.4.1 attention source: https://github.com/pytorch/pytorch/blob/v2.4.1/aten/src/ATen/native/transformers/cuda/sdp_utils.cpp
- S2 Clock study with 2080 Ti: https://arxiv.org/pdf/1905.11012
- S3 Duty-cycle tool: https://dev.to/yaro_dev/i-built-a-duty-cycle-throttler-for-my-rtx-4060-because-undervolting-wasnt-enough-2onn
- S4 nvidia-smi manual: https://docs.nvidia.com/deploy/nvidia-smi/index.html
- S5 Laptop power limit blocked: https://bbs.archlinux.org/viewtopic.php?id=302133
- S7 Guidance interval: https://arxiv.org/html/2404.07724
- S8 FasterCache: https://arxiv.org/html/2410.19355v2
- S10 audio.cpp LatentSync guide: https://github.com/0xShug0/audio.cpp/blob/HEAD/docs/models/latentsync.md
- S11 audio.cpp model page: https://huggingface.co/audio-cpp/LatentSync-1.6-GGUF
- S12 T4 report: https://github.com/bytedance/LatentSync/issues/374 (runner: https://github.com/zero5works/latentsync-t4)
- S13 LightCache, AnimateDiff table: https://arxiv.org/html/2510.05367v1
- S14 LatentSync torch.compile request: https://github.com/bytedance/LatentSync/pull/295
- S15 Triton for Windows: https://github.com/triton-lang/triton-windows (file sizes: https://pypi.org/project/triton-windows/)
- S16 Diffusers speed guide: https://huggingface.co/docs/diffusers/main/en/optimization/fp16
- S17 Compile cache rules: https://docs.pytorch.org/tutorials/recipes/torch_compile_caching_tutorial.html
- S18 LatentSync TensorRT: https://github.com/bytedance/LatentSync/issues/365 and https://github.com/bytedance/LatentSync/pull/366
- S19 TensorRT for RTX on a 2060: https://forums.developer.nvidia.com/t/tensorrt-for-rtx-on-rtx-2060-myelin-cudnn-graph-errors-but-works-on-rtx-3080ti/345797
- S20 TensorRT RTX in ONNX Runtime, requirements: https://nvidia.github.io/TensorRT-RTX-EP-ABI/prerequisites.html
- S21 TensorRT 8-bit: https://developer.nvidia.com/blog/tensorrt-accelerates-stable-diffusion-nearly-2x-faster-with-8-bit-post-training-quantization
- S22 Apple Core ML Stable Diffusion: https://github.com/apple/ml-stable-diffusion
- S23 TAESD: https://raw.githubusercontent.com/madebyollin/taesd/main/README.md
- S24 audio.cpp project and LatentSync request: https://github.com/0xShug0/audio.cpp and https://github.com/0xShug0/audio.cpp/pull/1001
- S25 stable-diffusion.cpp AnimateDiff guide: https://github.com/leejet/stable-diffusion.cpp/blob/HEAD/docs/models/animatediff.md
- S27 MLX port: https://github.com/sb1992/latentsync-mlx
- S28 iPhone 17 test: https://dev.to/phonediffusion/local-iphone-stable-diffusion-15-benchmark-ridiculously-fast-generations-llp
- S31 https://arxiv.org/html/2609.11936

Search snippet only:
- S6 https://rog-forum.asus.com/t5/rog-gaming-notebooks/guide-to-enable-quot-voltage-control-quot-in-msi-afterburner/m-p/564437
- S9 https://arxiv.org/html/2404.12382v1
- S26 https://github.com/pytorch/pytorch/issues/58123 and https://www.runaihome.com/blog/comfyui-black-image-output-fix-2026/
- S29 https://developer.apple.com/forums/thread/834805
- S30 https://github.com/Ph0rk0z/SageAttention2
