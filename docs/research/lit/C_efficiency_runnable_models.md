# Lit review C: efficiency and runnable models on 8 GB (checked 2026-12-21)

Tags: [read page] = I fetched the GitHub/HF/arXiv page itself. [abstract only] = only the arXiv abstract page or a search snippet. "not stated" = the page does not say.

## 1. Models with released weights

| Model | Open weights? | Licence | VRAM claim | Speed claim | Resolution | Worth testing on 8 GB? |
|---|---|---|---|---|---|---|
| MuseTalk 1.5 [read page] | Yes, plus training code | Code MIT; weights usable, but HDTF-trained weights need HDTF clearance for commercial use | Lowest test: RTX 3050 Ti laptop 4 GB, fp16 | 30fps+ on V100 (realtime script); 8 s video ~5 min on the 4 GB laptop | 256x256 face | Already our baseline |
| LatentSync 1.5 [read page] | Yes | Apache-2.0 (code) | 8 GB min | none stated | ~256 (data pipeline) | Already our base |
| LatentSync 1.6 [read page] | Yes | Model card says openrail++ | 18 GB min | none stated | 512 | Done: fits in 8 GB after our tweaks, 2-3x slower |
| Wav2Lip [read page] | Yes (Google Drive) | Personal/research/non-commercial only | not stated | not stated | 192x288 in "new models" | No: old GAN, non-commercial, already surpassed |
| KeySync (antonibigata/keysync) [read page] | Yes, HF toninio19/keysync | Apache-2.0 (repo) | not stated; HF demo capped at 6 s clips | none on repo. TBDub paper table: 1.05 FPS on H20 [read page] | "high resolution", no number | Maybe: Stability-generative-models based, likely heavy. Check only if cheap |
| X-Dub (KlingAIResearch) [read page] | Yes, public Wan2.2-5B version (2026-03-19) | Apache-2.0 | ~21 GB | no absolute timing; 25-50 steps | 512x512 crop | No: 5B, 21 GB, 30 steps |
| TBDub (HF TaoLiveAIGC/TBDub) [read page] | Yes, teacher and 2-step student | Apache-2.0 | Student 15.0 GiB peak at 512x512, 376 frames (RTX PRO 5000 72GB); `--cpu-offload` exists; not validated on 24 GB | 7.13 FPS on H20, 2 steps | 512x512 | Yes, with caveats (see Recommendation). DiT file is 12.59 GB, so needs 8-bit/4-bit or offload |
| VidDub (LAW1223 / HF AIPeanutman/VidDub) [read page] | Yes, DMD 2-step | Custom "source-available" (personal and academic OK; no company/hosting) | "16-20 GB+" | 11.3 FPS on H20 (prepared input) | 512 training; 1080p source validated via ComfyUI | Yes, best size fit: Wan2.1-VACE-1.3B backbone, 2.81B total |
| Lip Forcing (cvlab-kaist) [read page] | 14B student only. HF page confirms 1.3B student is NOT there ("coming soon") | Apache-2.0 | 14B ~37 GB (50 GB with runtime text encoding); H200 tested | 1.3B: 31 FPS (arXiv abstract); TBDub table lists LipForcing at 2.83 FPS on H20 | 512x512, 25 fps | No today: 14B is impossible. Re-check when 1.3B lands |
| EchoMimicV3 Flash (antgroup) [read page] | Yes | Apache-2.0 | 12 GB (Flash); no 8 GB claim | 8 steps; no timing | up to 768x768 | Maybe: it is audio-to-video, not mouth inpainting. 1.3B so quantisation might fit; low priority |
| FlashLips (CVPR 2026) [read page] | NO. Project page says "Code coming soon" (placeholder link) as of today | n/a | "single GPU" only | ">100 FPS" U-Net variant | not stated | Cannot test. Re-check periodically |
| Wan2.1 T2V-1.3B (base only) [read page] | Yes | Apache-2.0 | 8.19 GB (settings not stated) | 5 s 480p about 4 min on a 4090 | 480p | Backbone reference only |

Not usable or not confirmed open: ComplexSync (2609.29225: 1-step distilled, ">70 FPS", hardware and code not stated) [abstract only]; TurboTalk (2604.14580: 1-step, "120x" speedup, GPU/code not stated) [abstract only]; Hallo-Live (2604.23632: 2x H200, 20 FPS, code not stated; text-driven, not dubbing) [abstract only]; LiveSync (2610.23558: single-pass GAN self-training, no code link) [abstract only]; LipDub (LTX-based, only seen on a vendor blog, no primary repo found) so treated as unverified.

Cross-check from the TBDub paper (self-reported, 38 TalkVid clips, H20) [read page]: LatentSync 1.31 FPS, LSE-C 7.76; TBDub Student 7.13 FPS, LSE-C 7.16; LipForcing LSE-C 6.13; KeySync 6.97; X-Dub 5.66. MuseTalk not reported. Peak memory not reported for any method. TBDub is by the same group as the X-Dub lineage, so the ranking is not independent.

## 2. Prior work on cutting memory/steps

- Official LatentSync: `inference_steps` 20-50, 8 GB min for 1.5 [read page]. A ComfyUI wrapper suggests 10-15 steps for previews [search snippet, not verified]. The 1.6 HF card lists "two quantizations" by others [read page, contents not inspected].
- Diffusers memory guide [read page]: VAE slicing/tiling, model/sequential/group offload, fp8 layerwise casting. It warns slicing/tiling is unsupported for the Wan VAE, so these tricks do not transfer to Wan-based dubbing models.
- Quantisation: SVDQuant 4-bit W4A4 on 12B FLUX: 3.5-3.6x memory reduction, 3.0x speed-up over NF4 on laptop 4090 [abstract only]. ViDiT-Q for video DiTs: W8A8/W4A8, 2-2.5x memory, "negligible" quality loss [abstract only]. Both target transformers, not the LatentSync UNet.
- Distillation: DMD one-step, 2.62 FID ImageNet-64 [abstract only]. Used for video dubbing by TBDub (2-step) and VidDub (DMD r4) and Lip Forcing (2-step). TurboTalk, ComplexSync, FADA, TempoSyncDiff, AvatarForcing claim 1-few steps for talking heads [abstract only].
- EditYourself reports hybrid quantisation of a talking-head DiT, 2.5x speed-up [search snippet only].

Is our result known? Every ingredient (fewer steps, no-CFG or sequential guidance, VAE slicing, int8) is generic and documented. I found NO paper or repo that reports the combination on LatentSync, or any lip-sync model, with a measured peak-memory table and LSE-C parity (6.7 GB down to 2.1-2.7 GB, 5 steps). That is "not found", not "does not exist". The vendor-style 8 GB floor (README) is a default-config number. Defensible novelty is a measured engineering ablation, not a method. Note the memory claim is small-model (UNet ~1.3B-class) specific.

## Recommendation
1. TBDub Student (2 steps, Apache-2.0): its own paper claims ~5x LatentSync's FPS at slightly lower LSE-C (7.16 vs 7.76, self-reported); needs fp8/int8 plus `--cpu-offload` and short chunks to fit 8 GB. First try.
2. VidDub (Wan2.1-VACE-1.3B, DMD 2-step): smallest DiT among the released dubbing models. Licence is non-commercial for companies, fine for research. Try with 8-bit weights.
3. Keep LatentSync 1.5/1.6 and MuseTalk as the references; do not spend time on Lip Forcing (1.3B not released), FlashLips (no code), X-Dub (21 GB), Wav2Lip.
4. Comparison must be on our yardstick (SyncNet, closure, wrong-audio check). Published LSE numbers are self-reported on different clips.
5. Re-check Lip Forcing 1.3B and FlashLips code monthly.
6. Caveat: Wan VAE has no slicing/tiling in diffusers, so our VAE-slicing trick will not carry over; expect weight memory (12.6 GB TBDub file) to dominate.
