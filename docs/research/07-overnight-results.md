# 07 - Overnight experiment log (2026-12-16 night)

All numbers: LatentSync 1.5, fp16, RTX 2080 Super, source clip `face.mp4` (moving real face), 3-5 s sentences. Master table: `results/ledger.csv` (quality + cost per run), `runs/profile_v2.csv` (stage times and per-stage memory peaks, outside git; copy in `results/`). Scoring tools: `harness/eval/score_runs.py` (all metrics), `profile_latentsync.py` (timing/memory, many configs in one process).
Status legend: [measured] = number from a run; [n=1/2] = only 1-2 clips, inside the noise band until repeated on all 10 sentences; [invalid] = known bug.
Noise warning: runs on the CPU/GPU overlapped in places (timings marked "contaminated" below); quality metrics are unaffected by overlap (fixed seed).

## E2 Where the time goes [measured, warm run, 3.2 s of video, guidance 1.0, 20 steps]
total 55-57 s = diffusion (UNet) 24-26 s + face detection/alignment 16 s + image encode/decode 5-6 s + paste-back 4 s + model I/O 5 s. With guidance 1.5 (default) the diffusion part doubles (45 s). First run in a fresh process is slower (warm-up, ~+20 s).
=> The "real" generative work is under half of the cost; face alignment depends only on the source face, not on the audio.

## E1 Fewer denoising steps [measured, n=2 clips (s02_en, s06_es), guidance 1.5]
| steps | EN LSE-C / closure | ES LSE-C / closure |
|---|---|---|
| 20 | 6.27 / 0.43 | 5.92 / 0.50 |
| 10 | 6.19 / 0.46 | 5.76 / 0.51 |
| 5 | 6.26 / 0.45 | 5.80 / 0.53 |
| 2 | 6.18 / 0.51 | 5.40 / 0.54 |
(LSE-C higher = better sync; closure_depth lower = lips close more.) 20 -> 5 steps is inside the noise band; 2 steps starts to lose Spanish sync. Time: diffusion 45 s -> 6 s (guidance 1.5 -> 5 steps with guidance 1.0 measured 5.8 s).
**Confirmed on all 10 sentences** [measured, paired per sentence vs the 20-step baseline, guidance 1.5]:
| | LSE-D | LSE-C | closure_depth | mouth sharpness |
|---|---|---|---|---|
| 5 steps - 20 steps | +0.03 +- 0.18 | -0.05 +- 0.20 | +0.013 +- 0.021 | -0.017 +- 0.005 |
| 2 steps - 20 steps | +0.49 +- 0.33 | -0.53 +- 0.39 | +0.080 +- 0.093 | +0.001 +- 0.012 |
Means (EN / ES): 20 steps LSE-C 7.32 / 6.60, closure 0.38 / 0.45; 5 steps 7.38 / 6.44, 0.40 / 0.46; 2 steps 6.98 / 5.89, 0.47 / 0.52; MuseTalk 5.75 / 4.58, 0.74 / 0.79. So 5 steps is indistinguishable from 20 (inside the sentence-to-sentence noise), and even 2 steps stays clearly ahead of MuseTalk on both measures.

## Guidance (classifier-free guidance, 1.5 vs 1.0) [measured, n=2]
Guidance 1.0 halves the diffusion work but costs quality: closure 0.43 -> 0.62 (EN), 0.50 -> 0.65 (ES); LSE-C -0.9 (EN), -0.9 (ES). MuseTalk's closure was 0.74/0.79, so guidance 1.0 gives up most of LatentSync's closure advantage. Guidance is where the closure gain comes from: it is not a free saving.

## E3 Memory [measured]
- Resident weights after load: 2.9 GB fp16 (UNet 1.27 B params = 2.36 GiB, plus VAE, Whisper-tiny).
- Steady-state peak with guidance 1.0 + VAE slicing: 3.2 GB (3 runs EN, 2 ES, and at 5 steps). Without VAE slicing: 5.0 GB.
- Spikes to 6.4-6.8 GB occur the first time a new tensor shape is run. With the default (cuDNN v8 API) the cap env var does nothing; with `TORCH_CUDNN_V8_API_DISABLED=1 CUDNN_CONV_WSCAP_DBG=256` the spikes disappear (base 4.5 GB, g1.0+slicing 3.3 GB) at unchanged speed. This is a PyTorch/cuDNN artifact; the steady-state number is what would port to other runtimes.
- Frames per chunk 16 -> 8 -> 4: sync gets worse (EN LSE-C 5.39 -> 5.36 -> 4.29; ES 5.03 -> 4.58), so smaller chunks are not a free memory lever.
- Sequential guidance branches ("seq_cfg", first implementation): [invalid] it split the audio embeddings wrongly (LSE-C 0.5). Fixed in the profiler; rerun in batch r7.

## E4 Reuse work [measured, n=1-2]
- Face-alignment cache (compute once per source face): outputs identical (same LSE/closure to 3 decimals), time 49 s -> 24 s at 5 steps (timing partly contaminated by concurrent scoring).
- Half frame rate (generate every 2nd frame, then interpolate 12.5 -> 25 fps): diffusion time halves (24 -> 11 s). Quality vs full-rate guidance 1.0: EN LSE-C 5.39 -> 5.78 (blend) / 5.92 (motion-compensated), closure 0.62 -> 0.64/0.65; ES LSE-C 5.03 -> 4.58 / 4.76, closure 0.65 -> 0.69/0.70. Eye-area sharpness drops (0.47 -> 0.42 blend / 0.46 mci). Verdict: no large loss detected on 2 clips, Spanish slightly worse; needs the 10-sentence check.

## E7 Audio -> mouth opening, feasibility [measured, 6 real speakers, leave-one-speaker-out]
Ridge regression on log-mel features (+-4 frames of context) predicting the frame-by-frame lip gap of a speaker it never saw: mean correlation 0.16-0.23 (loudness alone 0.14); finds closed-lip frames 31-33% of the time (chance 25%). Weak: ~2,900 frames of casual speech and a linear model is far too little to conclude. Not trivial; a fair test needs far more audio-video data and a nonlinear model.

## Pending in this log
E5 quantization (8-bit weights: peak 2.1 GB measured; quality pending), mask-limited paste-back (E9: stock code pastes the whole 256x256 face over the frame, which is why LatentSync's eye area is only 0.47x as sharp as the source), 10-sentence confirmation of the cheap settings, CPU-only run (E8), draft-and-verify (E6).

## Literature leads (web search, 2026-12-16 night; NOT verified, titles/claims from search snippets only)
- [FlashLips (arXiv 2512.20033, CVPR 2026)](https://arxiv.org/abs/2512.20033v1): two stages, (1) a compact ONE-STEP latent editor trained with reconstruction losses only (no diffusion, no GAN) using a reference identity, a masked frame and a low-dimensional "lips pose" vector; (2) an audio -> lips-pose transformer (flow matching). Claims 109 FPS. This is exactly the "audio to mouth shape first, then a tiny renderer" idea. No code/weights found in search; [project page](https://azinonos.github.io/FlashLips/). Parameter count unknown.
- [Lip Forcing (arXiv 2606.11180)](https://arxiv.org/pdf/2606.11180): distils a 50-step lip-sync teacher into a 2-step streaming student; 1.3B student 31 FPS. Weights for the 1.3B student were not released (earlier finding).
- [TempoSyncDiff (arXiv 2603.06057)](https://arxiv.org/pdf/2603.06057.pdf): teacher-student consistency distillation for few-step audio-driven talking heads; CC BY-NC-ND 4.0 (research prototype).
- [MobilePortrait (arXiv 2407.05712)](https://arxiv.org/abs/2407.05712v2): lightweight one-shot head avatar, claims >100 FPS on mobile; audio-driven input supported.
- [ComplexSync](https://arxiv.org/pdf/2609.29225): diffusion lip-sync with single-step distillation, claims >70 FPS (device/size not stated in snippet).
- [LiveFace model card](https://huggingface.co/creatora/liveface/blob/main/README.md): claims per-avatar decoders of 1.3-12 M parameters distilled from a server teacher, 30+ FPS on budget phones, offline. Proprietary, self-reported, unverified. Note it matches the user's "one-time personalisation in the cloud, light run on the phone" shape.
- [VoiceNet (Interspeech 2025)](https://www.isca-archive.org/interspeech_2025/jin25b_interspeech.html): on-device phoneme alignment, ~6 ms on phone CPUs; a possible front-end for an audio -> mouth-shape step.
Implication for our results: LatentSync loses little quality going 20 -> 5 steps (E1), which is consistent with these few-step/one-step directions; the in-house test of a one-step student is the natural next experiment if one of these releases weights.

## Results added later in the night (all LatentSync 1.5 unless stated; 10 sentences = 5 EN + 5 ES; SyncNet favours LatentSync, so read sync as relative)

### Stack of cheap settings keeps quality [measured, n=10]
| setting | EN LSE-C | EN closure | ES LSE-C | ES closure | eye sharpness vs real |
|---|---|---|---|---|---|
| 20 steps, stock paste (baseline) | 7.32 | 0.38 | 6.60 | 0.45 | 0.47 |
| 5 steps + mask-only paste + crf-12 encode | 7.26 | 0.42 | 6.35 | 0.47 | 0.87 |
| same + 8-bit weights | 7.27 | 0.41 | 6.35 | 0.48 | 0.87 |
| same + 8-bit + half frame rate (generate 12.5 fps, interpolate to 25) | 7.56 | 0.43 | 5.88 | 0.50 | ~0.76 |
- Mask-only paste (paste back only the regenerated lower face over the original frame) restores the eyes/forehead: eye sharpness 0.47 -> 0.72 (stock encode) -> 0.87 (with better final encode). The stock encode (OpenCV mp4v intermediate + x264 with `-q:v 0`, which x264 ignores) costs about as much sharpness as the model does; the untouched source passed through the same chain keeps only 0.74-0.8.
- Quantisation: simulated 8-bit and 4-bit (group 64) weights give the same sync and closure as fp16 on 2 clips (LSE-C EN 5.39 -> 5.63/5.67, ES 5.03 -> 5.06/5.23). Peak GPU memory 2.1 GB with 8-bit (real int4 packing not tested; only simulated).
- Half frame rate: fine for English, costs Spanish sync (LSE-C 6.35 -> 5.88). Not free.
- Corrected sequential guidance (split the two guidance passes to save memory) gives the same quality as the normal path (the earlier "invalid" result was my bug) and 3.2-3.3 GB peak.

### Guidance strength is the lever for the lips [measured, n=5 per language, 5 steps]
| guidance | EN LSE-C | EN closure | ES LSE-C | ES closure | art_p90 (mouth opening) |
|---|---|---|---|---|---|
| 1.5 | 7.26 | 0.42 | 6.35 | 0.47 | 0.19 / 0.21 |
| 2.0 | 7.72 | 0.36 | 6.69 | 0.40 | 0.21 / 0.23 |
| 3.0 | 7.59 | 0.30 | 6.70 | 0.40 | 0.25 / 0.26 |
(real speakers: closure 0.14-0.34.) Guidance 2.0 improves both sync and closure in both languages over the default 1.5; 3.0 closes lips further but LSE-D gets worse (7.45 / 7.71) and mouth opening rises, so it may be exaggerating. Needs a human look before trusting: closure and SyncNet are proxies.

### LatentSync 1.6 (512-pixel mouth) fits in 8 GB [measured, n=1 EN + 1 ES so far]
- Setup note: the 1.6 code additionally needs kornia, kornia_rs, onnxruntime-gpu and insightface (face detector). insightface 0.7.3 has no Windows wheel and the C++ build tools are not installed, so I installed it from the hash-verified PyPI source with its unused compiled 3D-mesh module removed and replaced by a stub; face detection and landmarks do not use it. Done in a cloned conda env (`latentsync16`), the 1.5 env is untouched. Weights: ByteDance/LatentSync-1.6 `latentsync_unet.pt` 5.07 GB (+ whisper tiny).
- Memory/time (5 steps, guidance 1.5, sequential guidance, VAE slicing): fp16 peak 3.9-4.0 GB; 8-bit weights 2.7 GB. Wall 83 s (EN, 3.2 s clip) and 124 s (ES, 4.6 s clip), vs 33-60 s for 1.5 at the same settings. The 512-px VAE decode (12-17 s) and UNet (52-75 s) dominate.
- Quality, same two clips (1.5 stack -> 1.6): EN LSE-C 6.55 -> 6.26, closure 0.44 -> 0.43, mouth sharpness 0.20 -> 0.22, chin 0.78 -> 0.71; ES LSE-C 5.84 -> 5.46, closure 0.54 -> 0.61, mouth 0.23 -> 0.25. By eye (zoomed still, s02): cleaner lip edge and slightly more defined teeth than 1.5, shape more natural; skin still smooth. So: modest visual gain, no gain on sync/closure numbers, 2-3x the time. (1.6 numbers were run without mask-paste, so eye sharpness 0.54 is the stock paste; not comparable to the 0.87 column above.)
- 8-bit weights again change nothing (EN LSE-C 6.26 -> 6.29, ES 5.46 -> 5.40).
- A 10-sentence 1.6 run (with and without mask-paste, guidance 2.0) is queued; see ledger rows `lsx16_g20*`.

### E8: no-GPU laptop (tier B) feasibility, UNet only [measured]
One UNet call = 16 frames, batch 1, fp32 on the CPU (i7-10875H, 8 cores/16 threads; a typical corporate laptop is probably 2-3x slower). `results/cpu_unet_bench.csv`.
| | 4 threads | 8 threads | 16 threads | 8 threads, int8 Linear layers |
|---|---|---|---|---|
| LatentSync 1.5 (256 px) | 23.5 s | 15.6 s | 11.7 s | 12.8 s |
| LatentSync 1.6 (512 px) | 104.9 s | 70.0 s | 55.2 s | 61.6 s |
A 3.2 s clip (80 frames) at 5 steps with guidance needs 5 chunks x 5 steps x 2 = 50 calls:
- 1.5: about 13 min (8 threads) to 20 min (4 threads), ~10 min with int8 or 16 threads; guidance 1.0 halves it (but loses the closure gain).
- 1.6: about 58 min (8 threads).
Plus VAE and face alignment on the CPU (not measured here; on the GPU they were 20-30% of the time). Conclusion: today's model is not interactive on a CPU-only laptop even at 5 steps; per clip it is minutes-to-an-hour. Only a few-step/one-step distilled student (the FlashLips / Lip Forcing direction) would change this by 10-50x. Dynamic int8 on the Linear layers alone gives just 15-20% because convolutions dominate; a real int8 conv path would be needed.
Phone (tier A) was not measured: no phone available; the CPU numbers above are an upper bound on difficulty, not a phone test.

### Does the mouth "hover" / jitter? Mouth-stability metric [measured; `harness/eval/mouth_stability.py`, `results/mouth_stability.csv`]
Mouth position expressed in an eye-corner-based face frame (head movement and zoom cancel), 4 sentences x 4 methods + 6 real speakers + the source clip.
- Jerkiness (RMS second difference of mouth height/sideways position/width): generated clips are INSIDE the real-speaker range (mouth-height accel 0.011-0.018 generated vs 0.012-0.035 real; source 0.014). So the "hovering" the user sees is not frame-to-frame jitter of the mouth position.
- Mouth width / eye distance: source 0.62, real speakers 0.58-0.64, LatentSync 0.59-0.61, MuseTalk 0.55-0.58 (narrower = the pursed mouth seen in the stills). Guidance 2.0 does not change it.
- Nose-to-mouth distance / eye distance: source 0.445; both models 0.41-0.43 (the generated mouth sits about 5-7% closer to the nose). Different sentences than the source, so this is suggestive, not proof; real speakers vary 0.43-0.54 across people.
- So what could read as "hovering": a systematic offset/size of the mouth patch and the visible soft, paler patch around it (sharpness 0.2 of real at the mouth, smoothed lower face), not motion instability. Not testable with these landmarks; needs the user's eye on specific clips.

### LatentSync 1.6 vs 1.5, all 10 sentences, 5 steps, guidance 2.0, sequential guidance [measured, paired per sentence]
| | EN LSE-C | EN LSE-D | EN closure | ES LSE-C | ES LSE-D | ES closure | mouth sharpness (EN/ES) | mean wall | peak GPU |
|---|---|---|---|---|---|---|---|---|---|
| 1.5 | 7.72 | 6.94 | 0.36 | 6.69 | 7.28 | 0.40 | 0.23 / 0.23 | 52 s | 3.3 GB |
| 1.6 | 7.46 | 6.72 | 0.31 | 6.45 | 7.24 | 0.38 | 0.25 / 0.25 | 121 s | 4.0 GB |
Paired 1.6 minus 1.5 (mean +- sd over 10): LSE-C -0.25 +- 0.53, LSE-D -0.13 +- 0.36, closure -0.04 +- 0.08, mouth sharpness +0.022 +- 0.009. So: sync and closure equal within noise; mouth sharpness a small but consistent gain (0.23 -> 0.25 of real); 2.3x the time and 0.7 GB more memory. Not worth switching for a first on-device target; possible for a final high-quality render. (Chin/eye sharpness are not comparable here: the 1.5 runs used mask-only paste-back, the 1.6 runs did not because my mask-paste patch does not handle 1.6's tensor-based affine matrices. The earlier line "stock-paste" for the 1.5 guidance runs was wrong: those runs did use mask paste.)
