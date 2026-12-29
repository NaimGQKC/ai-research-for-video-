# 104b. Less work per second of video, without a graphics card (29 December 2026)

Desk research. Nothing was installed, downloaded or run.

**Marks.** **[us]** measured in this project. **[A]** measured by the authors, on their model and machine, not ours. **[C]** my arithmetic. **[G]** my guess. **(s)** seen only as a search summary. Web pages were read through a summarising tool: check exact cells before quoting them.

## What to try first

Base: one 20 s video with 10 s of face, 2 passes, no graphics card. About **3.1 hours** [C] from [our measured per-frame times](../JOURNAL.md): drawing 105 min, pictures from drawings 44, encoding the footage 22, voice 15.

| # | What | Saves (of 186 min) | Quality risk | Effort | Licence |
|---|---|---|---|---|---|
| 1 | **Check that the store we already built is used** with no graphics card | about 48 min from the 2nd video [C] | none (same picture, [us](78-store-per-person.md)) | minutes | our code |
| 2 | **Tiny picture decoder** (TAESD, being tested) | about 40 min [C, G] | medium: teeth, tint, flicker | code exists | [MIT](https://github.com/madebyollin/taesd) |
| 3 | **Reuse the sound's effect from pass 1 in pass 2** | about 26 min [C] | medium to high | half a day | our code |
| 4 | Token merging, keeping the mouth whole | unknown; 10 to 30 min [G] | medium | 1 to 2 days | [MIT](https://github.com/dbolya/tomesd) |
| 5 | Bake guidance into the model (distillation) | about 50 min [C] | unknown | weeks, rented-class card | [weights: openrail++](https://huggingface.co/ByteDance/LatentSync-1.6) |
| 6 | DeepCache | maybe 30 to 40 min [G] | high at 2 passes | 1 to 2 hours | [Apache-2.0](https://github.com/horseee/DeepCache) |

1 + 2 + 3 together: about **3.1 h down to 1.2 h** [C, G]. That assumes each passes its test, which is unlikely for all three.

**Rule for every test** (from [doc 75](75-new-ways-to-cut-compute.md)): it must look better than simply doing one pass fewer at the same cost.

## 1. The store (already built)

- [Doc 78](78-store-per-person.md) keeps face points, the two encoded pictures per frame and the **first answer without sound**. It is on by default [us].
- At 2 passes the network runs 4 times per block: (pass 1, pass 2) x (with, without sound). The stored answer removes 1 of 4, so **25 % of drawing** [C], not the 1 of 8 we counted at 4 passes. Encoding the footage (22 min) also disappears.
- It only helps when the same stretch of footage is used again. It was [once silently unused](87-the-more-you-make-the-faster.md); that was fixed. **Check:** the log line `PROFILE store used` on a no-card run.
- Filling the whole clip in advance (`lips.py learn`) would cost about 3 to 4 hours once on the processor [C, G]. Let it fill by itself instead.

## 2. Tiny picture decoder

- TAESD's decoder has 1.2 million numbers against 49.5 million in the normal one [A, [TAESD](https://github.com/madebyollin/taesd)]. No speed figure is given there.
- One outside figure: 0.3 to 0.4 s per 512 px picture on a Ryzen 9 7900, for the sister models TAESDXL and TAEF2 ([Invoke guide](https://invoke.ai/users-guide/image-generation/advanced-topics/tiny-autoencoder-previews/), (s)). Ours takes 10.5 s [us]. On our laptop I guess 1 s or less, so 44 min becomes under 5 [G].
- **Use it for decoding only.** The stored footage must stay encoded by the normal encoder.
- **If it flickers:** [TAESDV](https://github.com/madebyollin/taesdv) is the version with memory between frames, made for Stable Diffusion latents, [MIT](https://github.com/madebyollin/taesdv/blob/main/LICENSE). The author says it is about as fast as TAESD and gives no numbers. Untested with our model; block borders need care [G]. A small download, needs the owner's yes.
- [TAEHV](https://github.com/madebyollin/taehv) does **not** fit: its list has video models (Wan, Hunyuan and others), not our latents.

## 3. Reuse the sound's effect between passes (not tried yet)

**Idea.** Today: answer = with-sound + 0.5 x (with − without). Keep the difference from pass 1 and add it in pass 2, where only the with-sound run is made.

- This is **not** "guidance off in pass 2", which [failed](57-compute-plan-short-clips.md). The push stays, it is only a bit old.
- With the store, a second video then needs **2 network runs per block instead of 4**: the cost of 1 pass today, but with 2 passes [C].
- **Evidence elsewhere:** FasterCache reuses the difference (with a frequency correction) for several steps: 41.3 to 31.3 s, 1.32 times faster, little quality change [A, Open-Sora video model, 30 steps, [paper](https://arxiv.org/html/2410.19355v2)]. Adaptive Guidance saves 25 % by dropping late no-condition runs [A, text-to-image, [abstract](https://arxiv.org/abs/2312.12487)].
- **Not measured anywhere** at 2 steps or for lips. Our two passes are far apart (999 and 500), so the old difference may be the wrong size or shape [G].
- **Not the same as P83**, which [failed](87-the-more-you-make-the-faster.md): that guessed the difference from **other videos** or neighbouring frames. Here it is the same frame and same sound.
- **Test.** First, on saved answers, compare the size and match of the difference at pass 1 and pass 2 (the `first_dump` code does half of this). Then four practice clips: (a) full 2 passes, (b) reuse, (c) 1 pass. Pass: (b) within the P49 lip limits of (a) and better than (c). Then the owner's eye on the lip detail that pass 2 fixed.

**Guidance on only some blocks or frames:** I would not. The no-sound run can only be shortened by borrowing inner results from the with-sound run, and the sound enters those inner layers, so most of the push would vanish [G]. Skipping silent frames saves [at most 4 %](75-new-ways-to-cut-compute.md) [us].

## 4. Token merging

- Merges similar picture points inside the attention layers. On SD 1.5 at 512 px, 50 steps, RTX 4090: 10 % merged = 1.21 times faster, 30 % = 1.50, 50 % = 1.87; image score (FID) nearly unchanged; memory 1.1 to 3.8 times lower [A, [tomesd](https://github.com/dbolya/tomesd)].
- For us: the face score there says nothing about teeth or lips. LatentSync has its own 3D blocks, so the ready patch likely needs hand work [G]. The mouth area should never be merged.
- Possible side gain: less working memory [G].
- A December 2026 study of few-step video models found sparse attention lost to "one step fewer" (read for [doc 75](75-new-ways-to-cut-compute.md), arXiv 2612.10628). Token merging itself was not tested there.
- **First step, cheap:** time how much of one processor run is attention. Under a third: drop the idea [G].

## 5. Distillation (training a shortcut into the model)

**Guidance distillation** (one run does the job of two) is the sensible kind for us. It halves drawing at 2 passes, or saves 1 run of 3 once the store is used.

- **It can work for lips:** Lip Forcing's small student runs with no guidance in 2 steps. Its teacher setups score sync 7.13 (guidance everywhere), 6.81 (part of the steps) and 6.14 (none); the student with part-time teacher guidance keeps 6.81 [A, [paper](https://arxiv.org/html/2606.11180), a 14-billion teacher, not our model].
- **One step is worse:** the same paper says 1 step keeps rough mouth timing and loses fine articulation [A]. That matches what the owner saw in our 2nd pass. So do not distil to 1 step.
- **No ready distilled LatentSync found** (one search, not proof).
- **Cost.** Plain Stable Diffusion was distilled to 2 to 4 steps in about 32 A100 card-hours at 768 px [A, [LCM paper](https://arxiv.org/html/2310.04378v1)]. LatentSync's own lighter training at 512 px needs **20 GB** of card memory [A, [repository](https://github.com/bytedance/LatentSync)], so our 8 GB card is out for their recipe. A distillation without picture-space losses would need less; whether it fits in 8 or 16 GB I do not know [G].
- **Free cloud:** Modal gives $30 a month; a 24 GB L4 is about $0.74 an hour, so about 40 hours [A, [pricing](https://modal.com/pricing), C]. Probably enough for one try [G].
- **Blocker:** the owner declined training our own model. This needs a new yes.

## 6. DeepCache and similar reuse of inner results

- LatentSync **ships it**: its [repository](https://github.com/bytedance/LatentSync) code (`scripts/inference.py`) has `--enable_deepcache`, full run every 3rd step, meant for 20 steps (read in our local copy).
- On SD 1.5 at 50 steps: every 2nd step full = 1.45 to 1.50 times faster with almost the same score; the authors report clear loss at a gap of 20 [A, [paper](https://arxiv.org/html/2312.00858v2)].
- At 2 passes the only choice is: pass 2 reuses pass 1. That gap (999 to 500) is like a gap of 25 at 50 steps [C]. I expect it to fail, and pass 2 is exactly what fixes the lips.
- On talking heads, a cache made for them (LightningCP) got 2.3 to 3.15 times on many-step models but only 1.45 on a few-step one without guidance [A, [paper](https://arxiv.org/html/2509.00052); no code or licence seen].
- **TeaCache** and like skippers: they decide which steps to skip; with 2 passes there is nothing safe to skip [G].

## Not worth it

| Idea | Why |
|---|---|
| Draw fewer frames and fill in between | Tried [twice](../JOURNAL.md), lost sync [us]. In [one check](75-new-ways-to-cut-compute.md) 85 % of closed frames stayed closed, so about 1 closure in 7 was lost [us] |
| Skip silences | 9.8 % of face time is quiet, only 1.4 % in whole blocks [[us](75-new-ways-to-cut-compute.md)] |
| Reuse drawn mouths between videos | Does not work [[us](87-the-more-you-make-the-faster.md)] |
| More reuse across videos | Beyond the store, everything left depends on the words |
| Same idea, fewer seconds of face | Not a model trick, but still the biggest safe lever: every second not drawn saves about 17 min here [C] |
