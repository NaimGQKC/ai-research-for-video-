# Scout report: how to get sharp mouths on 8 GB (2026-12-18)

Tags: **[V]** = I opened the primary page (arXiv abstract/HTML or GitHub README). **[U]** = only seen in a search snippet or a third-party site. Pages were read through a summarising fetch tool, so treat exact numbers as "read, but re-check before quoting". Our own ideas are marked **[ours]**: no paper proves them.

## 1. Top 5 ideas for mouth sharpness (best first)

**1. Borrow real mouth detail from the same person's footage (retrieval + detail transfer).**
Why: RGOR (Sep 2026) says average mouths lack the person's own lip and teeth detail. It feeds 4 full-resolution real mouth crops (closed to wide open) straight into the network, bypassing the VAE (the image compressor) [V, abstract + HTML]. It fine-tunes LatentSync 1.6 on 4x RTX 5090, so we cannot copy the training. We can copy the idea at test time **[ours]**.
Cheap test (~1.5 h): for each generated frame, find the real frame with the closest mouth opening (landmarks), warp that mouth crop onto the generated mouth, and add only its high-frequency band (fine detail) at a fixed strength. Score with RGOR's "Tex" idea: inner-mouth high-frequency energy divided by the real video's (1.0 is perfect) [V]. Also run our closure metric and the wrong-audio check, because pasted detail can leak the real mouth shape.

**2. Check whether the VAE is the ceiling, then fine-tune only the VAE decoder.**
Why [ours]: at a 256 px crop, a 100x50 px mouth is only about 12x6 cells in the 8x-compressed latent. FlashLips also blames the VAE for some mouth artifacts [V].
Cheap test (~30 min): encode then decode REAL mouth crops with the SD-VAE, no model in between, and measure sharpness vs the originals. If the result is near 0.3, no UNet fix can pass it. If it is near 0.9, the VAE is fine and the loss/data is the issue. If the VAE is the cap, fine-tune the decoder alone on mouth crops of one person (small, fits 8 GB, does not touch timing).

**3. Change the loss, not just add a judge.**
FlashLips (Dec 2025) reconstructs with no GAN and no diffusion. It weights a lips-mask pixel L1 loss at 100 and adds VGG and face-perceptual losses [V]. VidDub (Nov 2026) says that on swapped-audio training samples the "match the original mouth" loss fights the sync loss, so it masks that loss and gets +0.833 Sync-C [V, abstract]. Our judge run blurred the mouth, which fits this conflict [ours].
Cheap test (~1.5 h, short run at `--stride 3`): MuseTalk fine-tune with heavy lips-mask L1 + perceptual loss on the mouth crop, and sync loss only on swapped-audio samples. Compare Tex and closure against run 2.

**4. Mouth-only restoration pass, done carefully.**
GFPGAN (Apache-2.0 [V]) and CodeFormer (NTU S-Lab licence, commercial terms not stated on the page [V]) are the usual add-ons. MuseTalk's own README suggests GFPGAN [V]. Frame-by-frame restoration flickers [U, search snippet on a 2024 benchmark].
Cheap test (~45 min): restore only the mouth box, fidelity weight 0.7 to 0.9, then smooth over time. Check teeth for hallucination (invented tooth shapes) and run the wrong-audio test.

**5. Native-512 model swap: HighSync, plus our existing LatentSync 1.6.**
HighSync (May 2026) claims to be the first lip-sync model native at 512x512; MIT licence, weights on Hugging Face, trained on VFHQ, CelebV-HQ and HDTF [V]. VRAM not stated. LatentSync 1.6 was retrained at 512 "to mitigate blurriness" [V], and we already measured only a modest gain.
Cheap test (~1.5 h): run HighSync on our 10 sentences, log peak VRAM, Tex and closure. Its quality claims are self-reported.

## 2. Models and papers

| Name (year) | Link | Claims | Licence | VRAM / speed | For us |
|---|---|---|---|---|---|
| RGOR (2026) | arxiv.org/abs/2609.38019 | Real HD mouth patches bypass VAE; keeps own lip/teeth detail [V] | Not stated; no code link found | Train 21.2 GiB x4 GPUs [V] | Copy idea (1), not code |
| TBDub (2026) | github.com/TaoLiveAIGC/TBDub | 30-step teacher + 2-step student, 512 px [V] | Apache-2.0 [V] | 15.0 GiB with `--cpu-offload`, 27.9 GiB without; 7.13 FPS on H20 [V]. Linux validated | Too big now; see traps |
| VidDub (2026) | github.com/LAW1223/VidDub | Wan2.1-VACE-1.3B, 2-step student, Whisper-small [V] | Source-available: personal/commercial by individuals OK, companies need permission [V] | 16-20 GB+ [V] | Loss idea (3); too big as is |
| X-Dub (2025/26) | github.com/KlingAIResearch/X-Dub | Mask-free dubbing on Wan2.2-TI2V-5B, 512 px [V] | Apache-2.0 [V] | ~21 GB; no quantisation, acceleration is a TODO [V] | Not on 8 GB |
| HighSync (2026) | arxiv.org/abs/2605.16918 | Native 512 px latent diffusion [V] | MIT [V] | Not stated | Idea (5) |
| FlashLips (2025) | arxiv.org/abs/2512.20033 | One-step editor, lips-weighted losses, 109 FPS on H100 [V] | Paper CC BY-NC-SA; code not mentioned [V] | ~250M-param UNet | Loss recipe (3) |
| LatentSync 1.6 (2025) | github.com/bytedance/LatentSync | 512 px, Apache-2.0 [V] | Apache-2.0 | 18 GB stated; we ran it in 8 GB with tricks | Baseline |
| MuseTalk 1.5 (2025) | github.com/TMElyralab/MuseTalk | Perceptual + GAN + sync loss; 256 px; MIT code [V] | Weights: confirm with HDTF terms for commercial [V] | 4 GB laptop works in fp16 [V] | Baseline. No MuseTalk 2.0 found |
| SyncAnyone (2025) | arxiv.org/abs/2512.21736 | Wan2.1-1.3B, 100 h data, 2 stages; stage 1 blurry, stage 2 fixes [V] | No code or licence stated [V] | Train 8 A100 | Shows blur then mask-free fix |
| UniSync (2026), LiveSync (2026) | arxiv.org/abs/2603.03882, 2610.23558 | Mask-free anchoring; self-training with GAN model [V abstracts] | No code found | n/a | Watch only |
| KeySync (2025) | github.com/antonibigata/keysync | Two-stage, leakage metric LipLeak [V] | Apache-2.0 [V] | Not stated | Leakage metric idea |
| LTX-2.3 LipDub (2026) | huggingface.co/lightricks/ltx-2.3-22b-ic-lora-lipdub | LoRA on 22B model; English only; gated [V] | LTX-2 community licence [V] | Not stated; 22B | Trap |
| InfiniteTalk (2025) | github.com/MeiGen-AI/InfiniteTalk | Regenerates head/body too; 480/720p [V] | Apache-2.0 [V] | fp8 only documented [V] | Trap |
| HDTR-Net (2023) | arxiv.org/abs/2309.07495 | Plug-in teeth restorer [V abstract] | Code not found | "300% faster than SR" (unclear) | Idea (4) if code exists |
| OrthoNet (IJCAI 2025) | ijcai.org/proceedings/2025/211 | Teeth aligner + memory stabiliser [U, search snippet] | Code not found | n/a | Same |
| SeedVR2 / FlashVSR | github.com/ByteDance-Seed/SeedVR, github.com/OpenImagingLab/FlashVSR | One-step video super-resolution [V] | Apache-2.0 both [V] | SeedVR2: one H100-80G for 100x720x1280, no low-VRAM mode [V]. FlashVSR: tested on A100/H200 only [V] | Trap |

## 3. Spanish and multilingual

- No open lip-sync model I found states Spanish support or Spanish training hours.
- MuseTalk: trained on HDTF plus a private set; README says audio in "various languages" works, no list [V]. LatentSync: training data not named; 1.5 notes better Chinese [V]. X-Dub, VidDub, HighSync, SyncAnyone ("multilingual", no list): no language list [V]. TBDub demo covers 7 languages, names EN/ZH/JA/KO/RU only [V]. LTX LipDub: English only [V].
- TalkVid dataset (Aug 2025, 1,244 h, CC BY-NC-SA 4.0): English 867.1 h and Chinese 248.9 h are the only per-language hours given. So at most ~128 h is spread over 13+ other languages. Spanish is in the 500-clip benchmark but its hours are not stated [V]. Use it as a Spanish test/fine-tune source for research only.
- MuEx (Oct 2025): 12 languages, 95 h, says English-heavy training causes wrong mouth shapes in other languages; Spanish not confirmed, no code found [V abstract].
- Our own finding (Spanish closes lips ~7% vs ~42% English) matches this English-bias story. Best fix [ours]: fine-tune on Spanish clips (TalkVid Spanish subset, or consenting Spanish speakers) after the sharpness problem is solved.

## 4. Looks good, probably a trap

- **Big video diffusion avatars (InfiniteTalk, Wan S2V, LTX, X-Dub, TBDub, VidDub).** They need 15-28 GB. TBDub's student still needs 15 GiB with offload [V]. InfiniteTalk regenerates the whole person, not just the mouth [V]. Only worth it if someone proves 4-bit quantisation works (nobody has shown it).
- **General super-resolution on the mouth (SeedVR2, FlashVSR).** Memory-hungry, untested on consumer GPUs [V], and a 100x50 px mouth has no real teeth detail to recover, so it invents some.
- **3DGS/NeRF per-person heads.** A search snippet says FLAME-bound GaussianTalker-style models miss fine detail such as teeth [U]. Also needs long training per person.
- **Chasing the sync score.** Every time we did, the mouth got blurrier.
- **Trusting self-reported benchmarks.** Every 2026 paper above is the authors' own claim.

## 5. Not verified

- VRAM for HighSync, RGOR, FlashLips, HDTR-Net, OrthoNet (not stated or no code).
- Whether RGOR, SyncAnyone, UniSync, LiveSync, OrthoNet, HDTR-Net release code. I found none.
- Spanish hours in any model's training set.
- Whether any 8-bit or 4-bit build of TBDub, X-Dub or VidDub exists. None found.
- OrthoNet and HDTR-Net full texts: the PDFs came back unreadable, so I only have abstracts/snippets.
- I did not open full texts of TBDub, VidDub, HighSync or X-Dub papers, only abstracts and READMEs.
