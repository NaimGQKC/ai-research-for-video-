# D8 - Other paradigms and community know-how (read 2026-12-21)

Tags: [read page] = fetched the primary page; [read issue #N] = fetched the issue/PR; [abstract only] = arXiv abstract page; [inference] = my reasoning; "not found" = looked, nothing. Marketing is marked MKT. Search-engine summaries are NOT counted as read pages.

## 1. Bottom line
- Nothing found that is a drop-in upgrade of "MuseTalk + tight paste" on 8 GB. Every open model that looks better is either 14B-class (InfiniteTalk), image-driven (not dubbing), or has no code (OmniSync, SyncAnyone, JUST-DUB-IT, LiveSync, RGOR).
- The community has the same complaint as you: blurry mouth, because MuseTalk's face is 256x256 [read page: MuseTalk README; read issue #244]. Their fixes are the ones you already found: tight masking (FaceFusion-style) and sharpening [read issue #335]. GFPGAN-style restoration makes it sharper but jittery [read issue #244 (guang-yao), Wav2Lip #620 title].
- Best cheap new idea: an automatic mouth-quality judge (best-of-N / reject-and-retry). One paper gives a mouth-crop metric correlating 0.765 with humans; SyncNet-based scores correlate weakly. See section 5.

## 2. (a) Warping / keypoint / older GAN approaches
- LivePortrait: code on GitHub; the paper has stitching + eye/lip retargeting MLPs [search summary, paper title]; the README page I read gives no licence text, no VRAM, no speed numbers (links to speed.md) [read page]. It is driven by a video/image, not audio. Use = neutralise the source mouth before lip-sync (what Sieve does, below), not a dubbing model.
- FasterLivePortrait: MIT code, TensorRT on Windows, "30+ FPS on RTX 3090" [read page]. Irrelevant to mouth quality.
- Ditto (antgroup): Apache-2.0, TensorRT/ONNX/PyTorch weights, one image + audio only, no video-driven mode [read page]. Not dubbing.
- Wav2Lip: personal/research/non-commercial only; commercial HD model is sold by Sync Labs; output face 96-based, HD model 192x288 [read page]. Tips: `--pads` to include chin, `--nosmooth`, `--resize_factor` [read page]. Wav2Lip issues: GFPGAN gives face tremor (#620), "lips shaky and not HD" (#515) [issue titles only].
- Wav2Lip-HQ (ESRGAN + BiSeNet blend): archived Feb 2023, no licence, self-described "not flawless" [read page]. Pattern equals "restore + tight segmentation paste" - you already do the paste half.
- VideoReTalking: Apache-2.0; 3 stages (expression normalisation -> lip sync -> identity-aware enhancement); Python 3.8 / torch 1.9 / CUDA 11.1 pins; no VRAM/speed stated; weights on Google Drive [read page]. Sieve docs say VideoReTalking has "better lip movement and resolution" than MuseTalk but MuseTalk better face fidelity [search summary of Sieve docs; not read directly].
- DINet: no licence stated; 256x256 mouth model released, face 416x320; needs OpenFace landmarks; trained on 363 HDTF videos [read page]. Old, weak generalisation [inference].
- IP_LAP: Apache-2.0; LRS2-trained; torch 1.10/py3.7; resolution not stated [read page].
- TalkLip, DiffTalk: not found (no page read).
- Diff2Lip: CC BY-NC 4.0 [read page]; weights on Google Drive; no VRAM.

## 3. (b) Latent / diffusion lip-sync with released weights
- KeySync: Apache-2.0 code, weights HF `toninio19/keysync`; 512x512; SVD-initialised UNet; HuBERT; 14 keyframes + interpolation; no VRAM/speed stated; degrades off-frontal; LipLeak 0.16 vs LatentSync 0.33 (lower = less source-mouth leakage) [read page; read paper]. Not compared with MuseTalk in paper. Weights licence (SVD heritage) not checked [inference].
- LatentSync: Apache-2.0; 1.5 ~8 GB, 1.6 ~18 GB inference [read page]. Open issues: #277 (1.6 "not better than 1.5"), #328 (blurry mask), #375 (lip line dissolves/teeth smear on still plates) [issue titles only]. PR #366 TensorRT-RTX: -32% time, peak VRAM 15.8 -> 12.6 GB on 5070 Ti, SSIM 0.98 vs baseline, author-reported, not merged [read issue #366].
- InfiniteTalk: Apache-2.0; on Wan2.1-I2V-14B-480P; sparse-frame video-to-video dubbing supported; fp8 checkpoint, `--num_persistent_param_in_dit 0` "very low VRAM"; no VRAM figure; 4-8 step LoRAs [read page]. 14B on 8 GB = heavy offload, hours per clip [inference].
- EchoMimic V3 (Flash): Apache-2.0; 1.3B; "12G VRAM" [read page]; image/audio-driven, no video-dub mode stated. EchoMimic V2: Apache-2.0, half-body, pose-driven; VRAM not stated [read page]. Neither fits 8 GB without offload [inference].
- StableAvatar: MIT; Wan2.1-1.3B; ~18 GB default, ~3 GB with sequential CPU offload (slow); ~3 min for 5 s on a 4090; image+audio only [read page]. Not dubbing.
- HuMo: Apache-2.0; 17B and 1.7B; 1.7B "lightweight on 32G GPU", ~8 min for 480p; no video input [read page]. SyncEdit (code, no licence/VRAM stated) uses HuMo-1.7B/17B + LTX-2.5 for training-free lip-sync editing [read page + abstract]. Too big.
- Sonic: CC BY-NC-SA 4.0, SVD-based, image+audio, tested 32 GB [read page]. Hallo3: MIT code but CogVideoX-5B derivative, H100 tested, image-driven [read page]. Not dubbing.
- OmniSync (NeurIPS 2025): no code/weights link on project page; Kling hosted app only [read page]. SayAnything: GitHub URL guessed returned 404; not found.
- 2026 papers, all [abstract only], none with code found: LiveSync 2610.23558 (mask-based GAN, self-training with confidence-filtered pseudo pairs, "low latency"); SyncAnyone 2512.21736 (diffusion transformer, two-stage, mask removal via pseudo-pairs); JUST-DUB-IT 2601.22143 (LoRA on audio-visual diffusion); Mask-free 2507.20953 (edit to closed mouth, then lip adaptation); RGOR 2609.38019 (see 6).
- Tiny/edge: LiteAvatar (audio-only, avatar data, CPU 30 fps claim, licence type not shown) [read page]; LiveFace (per-avatar 40-minute distilled mouth decoder, CC BY-NC-ND, weights proprietary, MKT speeds) [read page]; FlashLips (H100 numbers) is the one you already know. None do video-to-video dubbing of a real person.

## 4. (c) Community optimisation of MuseTalk / LatentSync
- MuseTalk README [read page]: MIT code, weights "any purpose" but 1.5 commercial use needs HDTF confirmation (flag for client work); 4 GB laptop GPU tested, 8 s video ~5 min fp16; no float16 can improve quality; 25 fps input advised; real-time mode caches the avatar (`preparation=True` once) - same idea as your cache. No 2026 maintainer updates.
- MuseTalk issues [titles/threads]: #377, #396, #384 "has anyone reached real time?"; #313 asks FPS after TensorRT; no TensorRT/ONNX port found. PR #219 (merged) = faster pre/post-processing. #423 (open, unreviewed) adds teeth-whiteness correction in blending and CodeFormer/GFPGAN scripts, no metrics [read issue #423]. #407/#422 blend-kernel tweaks (titles only).
- LiveTalking (Apache-2.0): supports wav2lip, musetalk, ernerf, ultralight; MuseTalk 42 fps (3080Ti) / 72 fps (4090); wav2lip256 60-120 fps; paste generated mouth back onto the HD video [read page]. So the UNet is not your bottleneck; it matches your 17 s core vs 96 s landmarks [inference].
- #195: Sieve zero-shot pipeline = LivePortrait neutralises source expression -> MuseTalk -> CodeFormer; reply "teeth still look vague"; sold at $0.50/min (a commenter's figure) [read issue #195]. SieveSync repo MIT, components MuseTalk+LivePortrait+CodeFormer [read page].
- ComfyUI nodes for MuseTalk exist (chaojie, AIFSH) [search summary only]. Quantised MuseTalk/LatentSync weights: not found.

## 5. Judges for best-of-N (key finding)
- THEval (talking-head benchmark, 17 systems) [read paper]: Spearman vs human ratings: Mouth Quality (MUSIQ on mouth crop) 0.765; Face Quality (TOPIQ) 0.699; Head Motion 0.763; Silent Lip Stability 0.484; their lip-sync metric 0.404; combined score 0.870. Existing metrics: LSE-C -0.164, LSE-D -0.269 (p 0.53/0.30), FVD 0.29, FID 0.21. Caveat: system-level (17 models), not per-clip choice between near-identical candidates.
- VoiceCraft-Dub supplement: LSE-D vs MOS correlation 0.36, "reference not definitive" [search summary only].
- RGOR (8 systems, human votes) [read paper]: DISTS 0.79 (p<0.05) and an enrollment-texture metric "Tex->1" 0.88 track humans; PSNR/MAE do not (~0 or negative). Reference-based, needs real footage of the same person (you have it).
- LiveSync trains on pseudo pairs kept by a confidence filter [abstract only] - closest published "automatic judge picks the keepers", but for training data, not test-time selection.
- Not found: any paper or repo doing test-time best-of-N for lip-sync and validating the judge against item-level human choices. [inference] MuseTalk is deterministic, so candidates must come from knobs (bbox_shift, mask margin, sharpening strength); LatentSync gives true seeds.

## 6. (d) Commercial hints (vendor docs = MKT unless physical advice)
- Sync Labs docs [read page]: tiers lipsync-2 (balance), lipsync-2-pro ("beards, teeth, fine detail"), sync-3 (hard angles, can animate closed lips). Input rules: frontal/near-frontal (a Luma guide says within 30 degrees [search summary]), even light, tripod, one speaker, 1080p, clean single-language speech, audio and video lengths close, export BT.709 SDR with yuv444p for compositing, enable occlusion detection. Hint [inference]: detail/teeth is sold as the premium tier = same bottleneck as yours; "needs natural speaking motion in input" = models condition on the source mouth motion. The lipsync-2 blog (zero-shot style learning) returned 404: not found.
- RGOR (paper, not product): per-person enrollment bank + 4 full-resolution mouth patches fed as pixels, bypassing the VAE (8x compression), on LatentSync-1.6, trained on 4x RTX 5090; no code found [read paper]. Direct support for your "real mouth from own footage" line (P5-P7), and for the claim that VAE compression is what blurs mouths [inference].
- HeyGen/Captions: not researched (no primary technical source).

## 7. (e) What cheap-dubbing teams do (evidence thin)
Only evidence found: Sieve pipeline (neutralise -> sync -> restore -> paste) [read issues], Sync input rules, MuseTalk/Wav2Lip tips, FaceFusion-style masking + "empty frame" to stop lip chatter [read issue #335]. No source describes retries or best-of-N in production: not found.

## 8. Ranked experiment list (max 10)
1. Mouth-quality judge validation: score your existing blind-rated clips with MUSIQ/TOPIQ on mouth crop + silent-lip stability + flicker; check agreement with owner picks. Gain: unlocks best-of-N and a cheap metric. Cost: CPU/GPU light (few hundred MB). Licence: libraries/weights not checked.
2. Best-of-N on knobs (sharpen strength x mask margin x bbox_shift, N=4) using judge from 1; test vs fixed setting by blind pair, >=30 items. Gain: medium. Cost: 4x the 17 s core, cached landmarks make it cheap. Licence: none new.
3. Per-person reference metrics (DISTS / texture-to-reference on mouth vs real frames of same person) as second judge. Gain: medium (RGOR 0.79-0.88). Cost: tiny. Licence: low.
4. Neutralise source mouth with LivePortrait retargeting before MuseTalk (Sieve recipe); measure closure and leak. Gain: unknown-to-medium; stops source-mouth leakage. Cost: small model, a few GB. Licence: MIT code, dependencies not checked.
5. Temporal-stable mouth restoration (CodeFormer on mouth crop + optical-flow smoothing) vs your sharpen baseline; known risk = jitter (#244). Gain: medium. Cost: low. Licence: CodeFormer weights not checked.
6. Input-QA gate from Sync docs (frontal <30 deg, no occlusion, 1080p, even light, close audio/video length, yuv444p BT.709 final encode) plus auto-reject of bad source clips. Gain: reliability. Cost: zero GPU.
7. LatentSync 1.5 (8 GB) + your tight paste + seed best-of-N using judge. Gain: true diversity of candidates. Cost: 2-3 GB peak (you measured). Licence: Apache-2.0.
8. Cheap enrollment mouth-bank: pick nearest real mouth patch by judge/DISTS and blend only for closure frames (B/P/M). Gain: addresses closure + sharpness. Cost: low. Licence: none.
9. KeySync smoke test (512, Apache-2.0) one 3 s clip with offload to see if it runs; only to read its leak behaviour. Gain: low-uncertain. Cost: very uncertain on 8 GB. Licence: SVD heritage unchecked.
10. InfiniteTalk fp8 on a 1 s clip, offload. Gain: quality ceiling reference only. Cost: very high time; not a product path. Licence: Apache-2.0 (base Wan licence not checked).

## 9. Table
| model | weights open? | licence | VRAM stated | paradigm | 1-day test |
|---|---|---|---|---|---|
| MuseTalk 1.5 | yes | MIT; HDTF check for commercial | 4 GB laptop tested; 5 min per 8 s fp16 | latent inpaint, 256 face | baseline |
| LatentSync 1.5/1.6 | yes | Apache-2.0 | ~8 / ~18 GB | latent diffusion | yes (1.5) |
| KeySync | yes (HF) | Apache-2.0 code | not stated | SVD keyframes + interp, 512 | no |
| Wav2Lip (+GAN) | yes | non-commercial | not stated | GAN 96px | no (licence) |
| Wav2Lip-HQ | partly | none stated, archived | not stated | GAN + ESRGAN + seg | no |
| VideoReTalking | yes | Apache-2.0 | not stated | 3-stage GAN + enhance | no (old env) |
| DINet | yes | not stated | not stated | deform-inpaint 256 mouth | no |
| IP_LAP | yes | Apache-2.0 (LRS2 data) | not stated | landmark + render | no |
| Diff2Lip | yes | CC BY-NC | not stated | diffusion | no |
| LivePortrait | yes | see repo (not read) | not stated | warp, video-driven | yes (as neutraliser) |
| Ditto | yes | Apache-2.0 | not stated | image+audio, TRT | no |
| InfiniteTalk | yes | Apache-2.0 | not stated (fp8, offload) | Wan 14B, sparse dub | no (smoke only) |
| EchoMimic V3 Flash | yes | Apache-2.0 | 12 GB | Wan 1.3B image-driven | no |
| StableAvatar | yes | MIT | ~3 GB offload / 18 GB | Wan 1.3B image-driven | no |
| HuMo 1.7B/17B | yes | Apache-2.0 | 32 GB class | text/image/audio | no |
| Sonic | yes | CC BY-NC-SA | 32 GB tested | SVD image-driven | no |
| Hallo3 | yes | MIT + CogVideo | not stated | image-driven | no |
| SyncEdit | code; weights via HF | not stated | not stated | training-free edit on HuMo | no |
| OmniSync, SyncAnyone, JUST-DUB-IT, LiveSync, RGOR | no code found | n/a | not stated | DiT / LoRA / GAN | no |
| LiteAvatar / LiveFace | partial / proprietary | unclear / CC BY-NC-ND | n/a | audio-only avatar | no |

Judge/metric tools for experiments 1-3 are not in the table; their licences were not checked.
