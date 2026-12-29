# Local talking-head video: architecture and open problems (29 December 2026)

## What I want from you

Find ways we have **not** listed to cut **memory** and **time** in this pipeline. For every suggestion give: the paper or repository (with a link), the licence, the measured saving and on what hardware, what it costs in quality, and how hard it is to add. Say clearly what is measured and what is your guess. Do not repeat what section 7 says we already tried.

## 1. Goal and limits

- A free app: a person types one line, gets a finished short vertical video of themselves speaking it (their face, their voice), English or Spanish from Spain.
- Success bar: runs on **any 8 GB laptop with no graphics card**. Running overnight is fine. Quality bar: the person would post it.
- No paid services, no rented compute, no training of large models. Only open weights with licences that allow commercial use.
- Input per person: one short filmed clip of themselves talking and a voice sample (13 to 30 s). No extra filming ever.
- Test machine: Windows 11, Intel i7-10875H (8 cores), 32 GB RAM, RTX 2080 Super 8 GB (used for comparison; the target has no GPU).

## 2. Pipeline

```
line of text
  -> [1] voice           Qwen3-TTS 1.7B (copies the person's voice from a sample)
  -> [2] word check      Whisper small + speaker fingerprint; wrong takes are redone
  -> [3] word timing     Whisper small (attention alignment), for captions
  -> [4] footage choice  calmest stretch of the person's filmed clip (no model)
  -> [5] mouth           LatentSync 1.6 (512 px) repaints the lower face to match the sound
  -> [6] paste           repainted face warped back into the filmed frames
  -> [7] graphics        HTML captions rendered by headless Chrome
  -> [8] mix and export  ffmpeg
```

Important: **stage 5 does not generate video.** It repaints a lower-face region on top of real footage. Head motion, eyes, hair, light and background are the real ones.

## 3. Stage 1, voice

- Model: Qwen3-TTS-12Hz-1.7B-Base (Apache-2.0). Parts: a language-model-like "talker" that writes audio codes at 12.5 per second, a codec decoder, a codec encoder (reads the sample), a speaker encoder (voice print).
- Engine: audio.cpp (C++ on ggml). Streaming mode, stateful decoder, fixed chunks of 12 frames.
- File: 6-bit mixed GGUF, 2.31 GB on disk. Loaded weights about 1.58 GB: talker 1.2, decoder 0.26, codec encoder 0.07, speaker encoder 0.05.
- Cloning mode today: in-context (the 30 s sample and its transcript are given to the talker as a prompt).

Memory without a GPU, one 7 to 9 s line (peak bytes held, 1 GB = 10^9):

| Setting | Peak GB |
|---|---|
| Today (6-bit, 30 s sample, in-context) | 6.94 |
| Memory-saver option, smaller working arenas | 6.94 (no effect) |
| 16-bit key/value cache | 6.92 |
| Smaller number types for other weights | 6.50 |
| 4-bit model file | 6.08 |
| 17 s sample | 6.36 |
| 10 s sample | 5.84 |
| `x_vector_only_mode` (voice print only, no sample codes) | 5.60 |
| voice print only + smaller types + 16-bit cache | 5.31 |
| voice print only + 4-bit + smaller types + 16-bit cache | 4.54 |

Where the memory goes today: loading takes about 2.9 GB, reading the 30 s sample lifts it to about 5.4 GB, speaking peaks at 6.35 GB (reserved). So most of the memory is working buffers, not weights. We do not know why the buffers are that large.

Quality: in one blind listen (one line, one seed, one listener) the voice-print-only and 4.5 GB versions both still sounded like the person. An automatic likeness score fell from 0.88 to 0.79 and 0.76. An earlier 30-take test failed the 4-bit file on words read correctly (25 of 30, needed 28).

Time without a GPU: about 4 s of computing per second of speech (34 to 37 s for a 9 s line).

## 4. Stages 2 and 3, checking and timing the words

- Whisper small stored in 8-bit, but **unpacked to 32-bit float in memory** on the CPU. Python, PyTorch, transformers.
- Speaker fingerprint: a small ONNX model (28 MB).
- Peak: checker about 3.6 GB, word timing about 3.5 GB (whole process).
- The checker used to run at the same time as the voice model (together about 11 GB). They now take turns.

## 5. Stage 5, mouth (the slow one)

- Model: LatentSync 1.6, a Stable Diffusion 1.5 style U-Net with temporal layers, working in a VAE latent space (sd-vae-ft-mse, 8x smaller than the picture).
- Sound features: Whisper tiny, fed in by cross-attention.
- Face picture 512 px wide, latent 64x64. Windows of 16 frames. Input channels 13: noise 4 + mask 1 + masked face 4 + reference face 4.
- U-Net: about 1.3 billion numbers. Stored in 8-bit (1.27 GB; 16-bit is 2.54 GB). On the CPU each layer is **unpacked to 32-bit float just before it runs and dropped after**, with the file memory-mapped.
- VAE stored in 16-bit (160 MB), run in slices.
- Sampler: DPM-Solver++ with 4 passes (timesteps 999, 645, 343, 24), 3 passes in the light setting.
- Classifier-free guidance 1.5: **every pass runs the U-Net twice** (with and without sound), one after the other.
- Framework: PyTorch eager, Python. No ONNX, OpenVINO, ggml or compiled graph yet.

Measured:

| | With the GPU | Without |
|---|---|---|
| 70 frames (2.8 s), 3 passes: U-Net | 31 s | most of the total |
| Picture decoding (VAE) | 7 s | about 10 s per frame in a short earlier test |
| Whole mouth step | about 1 minute + loading | more than 50 minutes |
| Peak memory | 3.3 GB of GPU memory | about 5.9 GB of RAM |

So a 30 s video with the face on screen half the time would need several hours on the CPU (estimate, not measured). Time, not memory, is the mouth step's problem.

## 6. The other stages

Graphics: headless Chrome about 0.9 GB. ffmpeg export about 0.4 to 0.7 GB. Paste and mix are small. Stages run one after another in the no-GPU mode.

## 7. Already tried (do not suggest again unless you know a different way)

Mouth:
- 8-bit U-Net weights: passed. 4-bit: failed (mouth sticks, skin colour shifts).
- Classifier-free guidance off, or only in part of the passes: failed, lip sync drops clearly. Guidance is what keeps the lips on the sound.
- Fewer passes: 20 down to 7, then 4 with a DPM plan: passed. 1 pass: not settled.
- Cropping the picture inside the U-Net: failed (colour shifts).
- Skipping the forehead in the picture decoder using stored averages: passed. The same trick in the U-Net: failed.
- Reusing per-person results that do not depend on the words (reference latents and so on): in use.
- Reusing drawn mouth movements between videos: does not work.
- Smaller mouth models (LatentSync 1.5 at 256 px, MuseTalk 1.5): judged clearly worse, rejected.
- Tiny VAE (TAESD): not tested; set aside on paper because it may blur teeth.
- Every second frame plus interpolation: an early test lost Spanish sync.

Voice:
- Table in section 3. 16-bit activations are refused by the engine.

## 8. Open questions

1. Why does this voice model need about 3 to 5 GB of working memory on 1.6 GB of weights in ggml, and how is that reduced? Can the sample be encoded once and the codes or prompt state saved and reloaded?
2. Is there a smaller voice-cloning model with a commercial licence that keeps a person's identity as well, in English and in Spanish from Spain?
3. What is the best CPU runtime for this U-Net and VAE (ONNX Runtime, OpenVINO, ggml / stable-diffusion.cpp, a compiled graph), ideally running 8-bit weights directly instead of unpacking to 32-bit? Also for laptop integrated graphics and NPUs.
4. Can guidance be baked into the model (guidance distillation) or the passes reduced to one or two (step distillation) for LatentSync at our scale, on one 8 GB GPU or a free cloud allowance?
5. Is there a newer lip-sync model, under a commercial licence, with less compute at equal quality at 512 px?
6. What would it take to run stages 1 and 5 on a recent phone?
