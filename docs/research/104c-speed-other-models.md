# 104c. Is there a much cheaper lip-sync model than LatentSync 1.6? (29 December 2026)

**Answer: no.** I found no model that is all four at once: much cheaper, as good or better at 512 px, commercially usable, and downloadable today. This was a quick web search (about 20 minutes), so "not found" does not mean "does not exist".

Nothing was downloaded or run. Page numbers were read through an automatic page reader, so check them on the page before quoting them in public. "Guess" means my own reasoning.

## The three closest candidates

| | TBDub (2-step student) | Lip Forcing 1.3B | DH_live mini |
|---|---|---|---|
| Can we download it? | **Yes** | **No** ("coming soon") | Yes |
| Licence | Apache-2.0, code and weights | Apache-2.0 repo | MIT repo; weights not licensed separately |
| Face size | 512 | 512 | 128 (184 in "mini 2.0") |
| Cheaper than our LatentSync? | Probably not (guess) | Probably yes, about 10x on a big GPU | Yes, by a huge margin |
| Memory | 15 GiB of GPU memory at best | not stated | very small, not stated |
| Quality | Better by their raters | Below LatentSync on sync and identity | Far below (guess) |
| Use for us | No on the laptop | Watch it | Phone "draft" only, if ever |

## 1. TBDub (Alibaba Taobao)

- Links: [code](https://github.com/TaoLiveAIGC/TBDub), [weights](https://huggingface.co/TaoLiveAIGC/TBDub), [paper](https://arxiv.org/html/2609.06144v1).
- Released for real: weights and inference code, under [Apache-2.0](https://huggingface.co/TaoLiveAIGC/TBDub). Third-party parts (HuBERT sound model, MediaPipe face points, Wan 2.2 picture decoder) keep their own licences. It is built on [X-Dub](https://github.com/KlingAIResearch/X-Dub).
- Size: the [student file is 12.59 GB](https://huggingface.co/TaoLiveAIGC/TBDub) in 16-bit, about 15.27 GB with helpers. Parameter count is not published. My guess from the file size: about 6 billion numbers, against 1.3 billion in our U-Net. No smaller-number version is listed.
- Measured speed: [7.13 frames/s against 1.31 for LatentSync](https://arxiv.org/html/2609.06144v1) on an NVIDIA H20 (a data-centre card) at 512 px. The LatentSync setting is only called "default best".
- Measured memory: [15.01 GiB with offload, 27.9 GiB without](https://github.com/TaoLiveAIGC/TBDub).
- Guess: we already run LatentSync with 4 passes instead of about 20, so TBDub's 5x lead would mostly disappear. It is not a speed win for us.
- Quality, their own test ([paper](https://arxiv.org/html/2609.06144v1)): in a small human study (38 clips, 3 raters, 0 to 5) visual quality was 3.80 for the student and 1.87 for LatentSync; lip sync 3.85 against 1.91. **But** LatentSync beat it on every automatic score shown (sync 7.76 against 7.16, identity 0.97 against 0.91).
- Teeth: discussed only in words. Nothing measured on b/p/m closures. No Spanish evidence found; the sound model is English-trained.
- Effort: high. Linux and NVIDIA only as published. No path to a CPU or phone without heavy shrinking.
- Worth one thing: as a **quality** check on a free cloud GPU, on our own footage (owner's call).

## 2. Lip Forcing 1.3B (not released)

- Links: [code](https://github.com/cvlab-kaist/LipForcing), [paper](https://arxiv.org/html/2606.11180v1), [weights page](https://huggingface.co/JinhyukJang/lipforcing/tree/main).
- Only the [14B model is downloadable](https://huggingface.co/JinhyukJang/lipforcing/tree/main) (28.6 GB, needs [37 to 50 GB](https://github.com/cvlab-kaist/LipForcing); already ruled out). The 1.3B one is still listed as coming soon.
- Why it matters: 2 passes, no guidance, so the U-Net-like part runs twice per chunk (we run ours 8 times).
- Measured ([paper table](https://arxiv.org/html/2606.11180v1), [H200 card](https://github.com/cvlab-kaist/LipForcing)): 31.6 frames/s against 3.23 for LatentSync at 20 passes. Against our 4 passes the gap would be smaller, perhaps 2 to 3x (guess).
- Quality (same table): sync score 6.88 against 8.10, identity 0.943 against 0.967, picture distance (FID) slightly better, 6.76 against 6.90. No teeth or closure test seen.
- One pass: a search summary of the [paper](https://arxiv.org/html/2606.11180v1) says one pass keeps rough mouth timing but loses fine articulation, so they use two. I did not read that section myself. It matters for our own one-pass question.
- Effort: unknown until released. A different kind of network (video transformer), so our 8-bit and layer-unpacking work would not carry over directly.

## 3. DH_live mini (tiny, not diffusion)

- Link: [repo](https://github.com/kleinlee/DH_live), MIT.
- Works from one video of the person, **no training per person**. Says it runs live on any phone with no GPU; a mobile-browser demo is linked.
- Cost (their claim): [about 39 million operations per frame (52 for mini 2.0)](https://github.com/kleinlee/DH_live), web package about 3 MB.
- Catch: face size 128 or 184, far under 512. The page also says [commercial web use involves asking to have the logo removed](https://github.com/kleinlee/DH_live). Read the licence and weights terms properly before any use.
- Quality: no independent evidence found. Guess: worse than MuseTalk, which you already rejected, so it would not pass the "I would post it" bar.

## Checked and not useful

| Model | Why not |
|---|---|
| [HighSync](https://github.com/saeed5959/high_sync) | Real weights, MIT, 512 px. But two U-Nets and [20 passes](https://arxiv.org/html/2605.16918v2), 10 GB: heavier than ours. Built on Stable Diffusion 1.5 and research video sets, so the MIT label may not cover everything (guess) |
| [X-Dub](https://github.com/KlingAIResearch/X-Dub) | Apache-2.0, but 5 billion numbers, about 21 GB, 30 passes |
| [KeySync](https://huggingface.co/toninio19/keysync) | Weights marked Apache-2.0, 512 px, but [built on Stable Video Diffusion](https://arxiv.org/html/2505.00497v1) (its own licence, not checked), [10 passes](https://arxiv.org/html/2505.00497v1), and slower than LatentSync in [TBDub's test](https://arxiv.org/html/2609.06144v1) |
| [Wav2Lip](https://github.com/Rudrabha/Wav2Lip) | Weights are non-commercial |
| [DINet](https://github.com/MRzzm/DINet) | No licence stated |
| [VideoReTalking](https://github.com/OpenTalker/video-retalking) | Code Apache-2.0, weights licence not stated, several chained models |
| [Ultralight-Digital-Human](https://github.com/anliyuan/Ultralight-Digital-Human) | Runs on phones, but needs training on 3 to 5 minutes of each person. Breaks our one-clip rule |
| [Duix-Avatar (HeyGem)](https://github.com/duixcom/Duix-Avatar) | Needs an NVIDIA card; [own licence](https://raw.githubusercontent.com/duixcom/Duix-Avatar/main/LICENSE) with limits |
| Ditto and its small copy | One photo, not our filmed clip; see doc 103 |

## Papers with nothing to download (watch list)

- [EfficientSync](https://arxiv.org/html/2608.18832) (August 2026). The most interesting idea: it moves real mouth textures from the person's own video instead of inventing them. Claims 245 billion operations per frame against 39,840 for LatentSync, and 718 MB against 11,704 MB, on an A100. Faces 416x320. Lip sync lower (7.59 against 9.04). No code, weights or licence found.
- [LiveSync](https://arxiv.org/abs/2610.23558): one-pass GAN. No code, size or speed found.
- [VidDub](https://arxiv.org/abs/2611.03404): 2-pass diffusion. A code link is given; no weights promised on the page.
- [Emo-LiveSync](https://arxiv.org/abs/2611.09074): add-on to LivePortrait. No code found.
- [StableDub](https://arxiv.org/abs/2509.21887): no code or weights found on the paper page.

## What real on-device apps use

- The things that really run on phones are tiny, low-resolution, mostly per-person models ([Ultralight](https://github.com/anliyuan/Ultralight-Digital-Human), [DH_live](https://github.com/kleinlee/DH_live), [Duix-Mobile](https://github.com/duixcom/duix-mobile)).
- I found no verified phone or no-GPU laptop app doing 512 px lip sync at our quality. Doc 103 has the MuseTalk iPhone port and one untested store claim.

## Related, not a new model

- [December 2026 case study](https://arxiv.org/abs/2612.11119): speeding up LatentSync 1.6 by compiling parts, caching and batched paste gave about 1.39x on an H100 (a data-centre GPU). Scripts are attached to the paper.
- [Another December 2026 paper](https://arxiv.org/html/2612.05183v1): fine-tunes LatentSync 1.6 with a lip-reading score. It is about quality, not speed; weights not released.

## Recommendation

Keep LatentSync 1.6 and make it cheaper (faster CPU engine, fewer or baked-in guidance passes). Check the Lip Forcing page now and then for the 1.3B weights. Do not switch.
