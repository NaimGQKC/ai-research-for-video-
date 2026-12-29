# 103. Edge compute scout: quality talking-head video on hardware people already own (29 December 2026)

Desk research; nothing downloaded or run. Adds to docs 49, 57, K2, J1 and `103-edge-plan.md`.

**Marks.** [us] measured in this project. [A] measured by the authors or vendor of that thing. [O] measured by someone else. [E] my estimate, arithmetic shown. (s) = seen only as a search summary. Web pages were read through a summarising tool.

## 1. Short answer

1. **A laptop without a graphics card can probably make today's picture, unchanged: about 3 to 6 hours a video** [E]. Never run end to end.
2. **Card memory is lower than we have been saying.** With the 8-bit file the lip step holds **2.9 GB** [us, doc 76], not 5 GB. A 4 GB card fits on paper.
3. **On iPhone, raw speed is not the first blocker** (about 10 to 20 minutes, best case [E]). The blockers are porting the motion layers, app memory, heat, and building an app (needs a Mac).
4. **The only lip sync found running on a real iPhone is MuseTalk** (lower quality): 16 to 19 frames/s on an iPhone 12 Pro [O].
5. **Nothing found for mid-range Android, or for AMD/Intel graphics, with any lip-sync model.**

## 2. Time for one of our videos

"Our video" = what `v15` needed: **105 network calls** [us, doc 82]. One call = 16 frames, with and without sound, one pass. About 12 s of face. Network only: picture coding, preparation and pasting are extra.

| Device | Basis | Our video | Mark |
|---|---|---|---|
| This laptop, RTX 2080 Super | 352 s for 105 calls, heat pauses included | 6 min | [us] |
| Same laptop, **processor only**, 16 threads | 55.2 s per half call (512 px, 32-bit), 16 Dec: 105 × 2 × 55.2 | **3.2 h** | [E] on [us] |
| Same, 4 threads | 104.9 s: 105 × 2 × 104.9 | **6.1 h** | [E] on [us] |
| Mac M4 Pro, [audio.cpp](https://github.com/0xShug0/audio.cpp/pull/1001) | 264 s per 16 frames at 20 passes [O]: 105 × 264 / 20 | 23 min | [E] |
| MacBook M1 Pro | 1.30 s per Stable Diffusion step [O, [STATWORX](https://github.com/STATWORX/stable-diffusion)]: 105 × 16 × 1.30 | 36 min | [E] |
| iPhone 14 Pro Max | 2.69 steps/s [A, [Apple](https://github.com/apple/ml-stable-diffusion), Aug 2023]: 105 × 16 / 2.69 | 10 min, floor | [E] |
| iPhone 12 Pro Max | 1.45 steps/s [A, same]: 1,680 / 1.45 | 19 min, floor | [E] |
| Mid-range Android | no reliable number | unknown | |
| AMD / Intel graphics | no number | unknown | |

Limits of these:
- The processor bench timed only 2 calls per setting: no long-run heat. Ordinary laptops are slower than this 8-core i7 (2020).
- The phone and M1 rows treat one frame-pass as one 512 px picture-step. They leave out the motion layers and heat. I assume Apple's step includes both guidance halves (from memory).
- Doc 49's "a day or two" was for 20 passes. It no longer applies.

## 3. Methods

### 3.1 Redraw the mouth on a filmed person (our task)

| Method | Measured | Quality | Licence; code and weights | For us |
|---|---|---|---|---|
| **LatentSync 1.6**, 512 px (today) | 2.9 GB, 1.92 s per call cool [us] | best by the owner's eye | code Apache-2.0; [weight card](https://huggingface.co/ByteDance/LatentSync-1.6) says openrail++ (commercial allowed with use rules, my reading) | baseline |
| LatentSync 1.5, 256 px, 8-bit | 2.1 GB, about 13 min per 3 s on processor [us, 16 Dec] | teeth looked strange [us] | same family | fallback only |
| [MuseTalk 1.5](https://github.com/TMElyralab/MuseTalk) on a 4 GB card (RTX 3050 Ti laptop) | 8 s video in about 5 min [A] | 256 px, one pass, softer | MIT; authors say weights usable commercially, their FAQ says confirm with HDTF | fits 4 GB today |
| MuseTalk 1.5 Core ML, iPhone 12 Pro ([PR 5](https://github.com/AhmadAFS1/MuseTalk/pull/5), [PR 7](https://github.com/AhmadAFS1/MuseTalk/pull/7), Oct to Nov 2026) | 16 to 19 fps at playback; network split in two parts (330 + 486 MB, 8-bit) or iOS kills it [O] | face error to the original 0.18 to 0.30 of 255 on Mac [O]; no human verdict yet; their number check fails on the Neural Engine | fork of MIT code; harness public, no model pack named | best phone lead |
| [MuseTalk 1.5 MLX](https://huggingface.co/mlx-community/MuseTalk-1.5-q8) | about 34 faces/s, about 7 GB, M-series unnamed [O] | not judged | MIT; weights 1.64 GB | Mac, light level |
| [VidDub](https://arxiv.org/abs/2611.03404), [TBDub](https://arxiv.org/pdf/2609.06144), 2 passes | 13.8 and 15 GB peak on server cards (K1) | follow speech well | VidDub limits companies | too big |
| BonFrame 4-step LatentSync [ONNX pack](https://huggingface.co/kingfang008/BonFrame-LatentSync-ONNX) | none | none | **no model card, no licence** | leave alone |
| [EfficientSync](https://arxiv.org/abs/2608.18832) (Aug 2026), re-uses real texture | 166 fps, card unnamed [A] | paper only | no code stated | watch |

### 3.2 Warping and photo-driven methods

| Method | Measured | Quality and catch | Licence |
|---|---|---|---|
| [Ampixa talkinghead](https://github.com/Ampixa/talkinghead) (small copy of Ditto) | 36.5 ms/frame M4 Pro; browser 245 ms; processor only: 8.6 s clip in 23 to 30 min on a busy Ryzen 5; 173 MB [A] | LSE-C (sync score) 7.94; their table: LatentSync 9.97, real video 8.75 [A]. From **one photo**; video mode "not ready" | Apache-2.0 (weights not stated separately) |
| [Ditto](https://github.com/antgroup/ditto-talkinghead) | no speed stated | documented input is a still image, not our filmed clip; ships InsightFace detector files | Apache-2.0 |
| [MobilePortrait](https://arxiv.org/html/2407.05712v2) (CVPR 2025) | 15.8 ms iPhone 14 Pro, 25.5 ms iPhone 12 [A] | one photo; audio part is a baseline; **no code stated** | none |
| LivePortrait-like | no phone or browser lip number found | opens the mouth, does not form speech sounds by itself | InsightFace parts are non-commercial |

Warping can reach small chips, but it gives a talking photo, not our filmed head movement.

### 3.3 Per-person small models

| Method | Needs | Measured | Catch |
|---|---|---|---|
| [Ultralight-Digital-Human](https://github.com/anliyuan/Ultralight-Digital-Human) | **3 to 5 min** of video; graphics card to train (time not stated) | under 10 ms/frame on an RTX 2080; phone real time by the author's informal test, code not included [A] | about 160 px ([table](https://github.com/kleinlee/DH_live)); Apache-2.0 |
| [DH_live mini 2](https://github.com/kleinlee/DH_live) | one video, no training | 52 million operations a frame; phones and browsers [A] | 184 px face; MIT, removing the logo needs their permission |
| [InsTaG](https://github.com/Fictionarry/InsTaG) (3D splats, CVPR 2025) | 10 s of video | no train time or phone speed stated | **research only** |
| [MimicTalk](https://arxiv.org/pdf/2410.06734) | a few seconds | 15 min on an A100, about 8 GB [A] (s) | phone speed not stated; licence not found |

**Verdict: not for us now.** We have about 45 s, the owner wants no extra filming and no own training, and none shows 512 px quality on a phone.

## 4. Engines and ports

| Engine | What exists and was measured | What is missing |
|---|---|---|
| **Core ML / Neural Engine** | Apple's table above; advises 6-bit or more, splitting the network, over 2 GB peak [A]. MuseTalk port in 3.1 | **No LatentSync Core ML port found.** Motion layers must be rewritten |
| iPhone app memory | about 6 GB cap even on 12 GB Pro Max [O] (s, [forum](https://developer.apple.com/forums/thread/834805)) | older and cheaper phones get less |
| Newer iPhone speed | iPhone 17: 512 px, 30 steps in 13.7 s [O, [post](https://dev.to/phonediffusion/local-iphone-stable-diffusion-15-benchmark-ridiculously-fast-generations-llp), Jun 2026], about 2.2 steps/s with overhead | no sustained heat test |
| **MLX** | [latentsync-mlx](https://github.com/sb1992/latentsync-mlx): 14 s against 32 s (PyTorch) per 16 frames [A] | chip unnamed; default is 256 px at 20 steps; do not quote for 512 |
| **audio.cpp** (GGUF-style, [LatentSync guide](https://github.com/0xShug0/audio.cpp/blob/HEAD/docs/models/latentsync.md)) | runs LatentSync 1.6; CUDA, Vulkan, Metal, processor builds; 8-bit file 2.1 GB (K2) | **no published Vulkan, AMD or Intel number**; uses InsightFace (non-commercial); no moving borders, no tight paste |
| **DirectML** | talkinghead: 113 to 123 ms/frame against 1.8 to 2.0 s on processor, RTX 3050 Ti laptop [A] | [Microsoft: "sustained engineering"](https://learn.microsoft.com/windows/ai/directml), new work goes to Windows ML. No LatentSync port found |
| **ExecuTorch** | no diffusion lip sync found (s) | |
| **WebGPU** | talkinghead 245 ms/frame on M4 Pro [A] | no 512 px diffusion lip sync found |
| **Android** | Stable Diffusion under 15 s for 20 steps, Snapdragon 8 Gen 2 [A] (s, [Qualcomm](https://www.qualcomm.com/news/onq/2023/02/worlds-first-on-device-demonstration-of-stable-diffusion-on-android), 2023) | flagship only; no lip-sync port measured |
| stable-diffusion.cpp | has the related AnimateDiff (K2) | no LatentSync |

## 5. Voice on a phone or a processor

| Model | Size, speed, memory | Spanish | Licence | Note |
|---|---|---|---|---|
| **Qwen3-TTS 1.7B** (ours) | this laptop's processor: **34 to 37 s for a 9 s line, 6.9 GB memory** [us, doc 58] | yes; needs a Spanish sample for a Spain accent [us] | Apache-2.0 | processor is solved; memory is tight on 8 GB |
| Qwen3-TTS 0.6B | Apple M1, 8-bit: 0.69 s per audio second, about 3 GB [O, [C port](https://github.com/gabriele-mastrapasqua/qwen3-tts)] | yes | Apache-2.0 | likeness not tested by us |
| Qwen3-TTS on iPhone ([Echovo app](https://heise.de/-11172097), Feb 2026) | 1.9 GB per model, iPhone 17 Pro Max, "RTF 4.074" (direction not explained) [O] | yes | app | also [on Android](https://github.com/Renakoni/VoiceBag) (s) |
| [Pocket TTS](https://efraingaray.com/en/blog/pocket-tts/) 100M | 2019 i5: 6.1 s of audio in 9.5 s; 54 s in 23.8 s [O] | yes, weaker: 13.4 % word errors against Qwen 3.7 % (one user) | code MIT, weights CC BY 4.0, cloning gated (s) | phone ports exist |
| [MOSS-TTS-Nano](https://github.com/OpenMOSS/MOSS-TTS-Nano) 100M | streams on 4 processor cores [A] | yes | **unclear**: "not yet licensed for redistribution" | Core ML build 368 MB ([speech-swift](https://github.com/soniqo/speech-swift)) |
| [Phonon](https://gradium.ai/blog/release-phonon-open-weight) 40M (Oct 2026) | 75 MB; far faster than real time [A] | yes | **non-commercial** (only the English 31M is Apache) | not usable |
| ZONOS3-Mini (J1) | 1.16 GB; runs in a browser | yes | Apache-2.0 | not heard by us |

The owner chose Qwen because only it sounds like them. A phone would need 0.6B and a new ear test.

## 6. Apps that say they run on the device

| App | What runs on the device | What does not, or is unproven |
|---|---|---|
| [Duix-Mobile](https://github.com/duixcom/duix-mobile) | avatar drawing on iOS and Android, reply under 120 ms on Snapdragon 8 Gen 2 [A] | your avatar is made by writing to the company (15 s to 2 min of video); [licence](https://github.com/duixcom/duix-mobile/blob/main/LICENSE) asks for a new one above 1,000 monthly users |
| [CharaTalk](https://apps.apple.com/app/id6792459923) | says talking photos are made on the phone (s) | store claim, not tested |
| [AI Content Lab](https://apps.apple.com/app/id6786120197) | says lip sync runs on the device, iPad (s) | store claim, not tested |
| Echovo | voice copy | no video |

I found **no app that makes a filmed person say new words at our quality, fully on a phone**. One short search, not proof.

## 7. Three routes

Score = quality × chance / work; my judgement, 1 to 5.

| Route | Reaches | Quality | Chance | Work | Score |
|---|---|---|---|---|---|
| **R1** Today's model on the processor, overnight | any laptop with enough memory | 5 | 4 | 1 | 20 |
| **R2** Today's model on small or other-brand graphics | 4 GB cards, then AMD, Intel, Mac | 5 (4 through audio.cpp) | 3 | 2 | 7.5 |
| **R3** Light level on the phone (MuseTalk) | iPhone first | 2 | 3 | 5 | 1.2 |

No-build option for phone owners: film and order on the phone, render on their own computer.

### R1. Processor only
**Experiment (under a day).** Run our pipeline with the graphics card hidden: 8-bit file, 4 passes, one 5 s hook. About 44 calls (105 × 5/12), so 44 × 2 × 55.2 = **about 1.4 h** of network time [E], 2.6 h at 4 threads. Log time per stage and peak memory. The same line on the card is the control.

**Pass:** finishes; program memory at most 6 GB (so an 8 GB laptop can run it); full video worked out at under 8 h even at 4 threads; sync score at most 0.15 below the card's clip; no new fault in mouth stills.

**Risks:** code that assumes a graphics card; 32-bit maths makes memory the likely failure (weights 5.07 GB in 32-bit, so use the 8-bit 1.27 GB file and unpack per layer); heat.

### R2. Small card, then other brands
**Step a (about an hour).** Same clip with our program capped. **Pass** (as in the edge plan): finishes, whole card under 3.5 GB. A cap is not a real 4 GB card: GTX 16xx cards are reported to give black pictures in half precision (K2, snippet).

**Step b (needs the owner's yes: program 92 MB, model 2.1 GB).** audio.cpp Vulkan build on this laptop, on the NVIDIA card as a stand-in, and on the Intel graphics if it shows up (not checked). **Pass:** finishes; sync score at most 0.3 below ours; on Intel, under 8 h per video. Research only: replace InsightFace before any product.

### R3. Is a light picture good enough for a phone?
Do this **before** any phone work. No phone needed.

**Experiment.** MuseTalk 1.5 on today's footage and line, tight mouth paste, once with the normal picture decoder and once with the tiny one the iPhone port uses (TAESD, small download, owner's yes). Blind next to LatentSync.

**Pass:** the owner says "I would post this" for the tiny-decoder clip. Losing side by side is allowed. The owner earlier said the quick version was not wanted, so expect a possible no.

**If it passes:** phone drawing time is about 300 frames / 16 = 19 s [E]. Still to build: preparing the person on the phone, the paste, the app, on a Mac. **If it fails:** the only phone path to quality is a LatentSync Core ML port (weeks, motion layers rewritten, about 10 to 40 minutes a video if heat doubles the floor [E]).

## 8. Not verified

- No end-to-end processor run at 512 px; the CPU numbers are network calls only.
- Nothing on Mac, iPhone or Android was run by us.
- Memory on a real 4 GB or 6 GB card.
- Licences of training data behind LatentSync and MuseTalk weights (see I1).
- Voice likeness of any small voice model.
- The Apple forum page answered "too many requests"; not retried.
