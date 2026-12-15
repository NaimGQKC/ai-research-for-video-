# Quality gate plan: can a €0 local talking head pass a picky client?

Status: draft, 2026-12-15. Budget: €0 (laptop only, RTX 2080 Super, 8 GB VRAM).
Rule for this doc: every claim is tagged **[verified]** (read at a primary source), **[secondary]** (blog, forum, third-party report) or **[assumption]** (my guess, to be measured).

## 1. The one question

Can an open model running on an 8 GB laptop make 3–5 second talking-head clips that a picky real-estate client would accept next to HeyGen?

Everything else (speech-weighted compute, repair, phone port, product) is pointless if this fails. So this is the gate.

## 2. Reframe that fits 8 GB: lip-sync a real clip, don't generate a whole person

Full "image + audio → video" avatar models are huge. In the only independent benchmark I found, every model except one needed 34–61 GB VRAM [secondary: tight-studio benchmark, Modal H200/L40S, one portrait, one sentence, unblinded]. The exception, SoulX-FlashHead Lite, fits (5.8 GB) but the author found a tight crop, softer identity and weaker mouth movement.

The alternative: record the person once (60–90 s), then re-draw **only the mouth area** to match new audio (lip-sync / "dubbing" models). Everything else is the real person: real skin, body, background, blinks. This should look more real than full generation, and the models are smaller. **[assumption: to be tested; this is my hypothesis, not a finding.]**

It also matches the product idea: the "hook" beats are the only talking-head parts; the rest is photos/text over voice-over.

## 3. Candidates, ordered by how well they fit 8 GB

**Laptop facts (measured 2026-12-15):** Windows 11 Home, RTX 2080 Super 8 GB, 32 GB RAM, about 38 GB free disk. Consequences: disk is tight (install one model at a time, delete unused), and InfiniteTalk (needs 45 GB+ RAM per its creator) is out.

**Order revised after reading the repos:** MuseTalk 1.5 goes first. Its README says it was tested on a 4 GB RTX 3050 Ti laptop in fp16 (an 8-second video took about 5 minutes) and ships Windows commands, MIT code licence **[verified, README]**. LatentSync's scripts assume Linux/bash, the repo's default setup is now the 18 GB 1.6, and the README doesn't say which config goes with 1.5, so it's second.

| Tier | Model | What it is | 8 GB fit | Notes |
|---|---|---|---|---|
| 1 | LatentSync 1.5 | Mouth-area diffusion lip-sync on an existing video | Official README: 8 GB minimum **[verified via README as quoted in search; re-check on install]** | Lower face resolution than 1.6 (I believe 256 px; check) |
| 1 | MuseTalk 1.5 | Mouth-area inpainting, built for speed | About 8 GB at 256×256 **[secondary]** | Known risk: soft teeth/mouth detail (assumption) |
| 1 | SoulX-FlashHead Lite | 1.3B full avatar from one image | 5.8–6.4 GB **[secondary, sources differ]** | Benchmark: weaker mouth movement |
| 2 | LatentSync 1.6 | Same, higher resolution (512 px) | Official: 18 GB **[verified via README]** | Try with half precision + CPU offload + smaller crop; may not fit |
| 3 | InfiniteTalk (Q8 GGUF + block swap) | Big Wan-based avatar | Creator claims 8 GB VRAM **and 45 GB+ system RAM** at 540p **[secondary]** | **Dropped: laptop has 32 GB RAM.** No timings anywhere either |

Not on the €0 path (reference only): EchoMimicV3-Flash, LongCat-Video-Avatar, LiveAvatar, SoulX-FlashTalk, Wan2.2-S2V (34–61 GB).

**Old-GPU warnings (2080 Super is Turing, 2019):**
- No bfloat16 support; PyTorch errors or silently falls back to a slower/bigger format. Use float16 and watch for NaN (blank/garbage frames) **[secondary]**.
- FlashAttention-2 needs newer cards; expect the slower standard attention path **[assumption]**.
- Many repos assume bf16 and a newer GPU, so "it fits in VRAM on paper" can still mean "it doesn't run". Budget time for this.

Speed: even on an H200 every tested model was slower than playback **[secondary]**. On a 2080 Super expect much slower. That's fine overnight, but we must measure it.

## 4. Test set (10 clips × ~5 s)

Same set for every model. Chosen to hit the failures clients complained about (lips not closing on p/b/m, odd syllables), plus pauses, numbers and Spanish.

| # | Language | Sentence | Stress |
|---|---|---|---|
| 1 | EN | "Beautiful bright apartment, three bedrooms, perfect for a big family." | b, p, m, f |
| 2 | EN | "Book a private viewing before the price moves." | b, p, v, m |
| 3 | EN | "The kitchen opens onto a spacious balcony." | k, p, b |
| 4 | EN | "Call me today. We have only two units left at this price." | pause, numbers |
| 5 | EN | "Maybe? Maybe not. Let me show you why." | m, short pauses |
| 6 | ES | "Piso luminoso de tres habitaciones, con balcón y vistas al mar." | p, b, m, v |
| 7 | ES | "Reserva tu visita privada antes de que suba el precio." | b, p, v |
| 8 | ES | "Esta propiedad es perfecta para una familia grande." | p, f, m |
| 9 | ES | "Llámame hoy, solo quedan dos viviendas a este precio." | ll, m, pause |
| 10 | ES | "¿Buscas una buena inversión? Mira esto con calma." | b, m, question tone |

**Ground truth trick:** the reference person records themselves saying these 10 sentences. We then drive the models with that audio and compare mouth movement against the real video (this gives real lip-landmark error, not just a sync score).

Consent: use your own face, or someone who agreed to be used. Don't use a client's face without their OK.

## 5. What we measure

Per clip, per model:
- Wall-clock time, peak VRAM, whether it crashed.
- Lip-sync scores (SyncNet-based LSE-D / LSE-C) and lip-landmark distance against the real recording.
- Blind human rating: 5 people, each clip shown mixed with the HeyGen version of the same script, score 1–5 for "would you post this?" and tick boxes: lips don't close on p/b/m, mouth looks mushy, face drifts, sounds wrong in Spanish.

Numbers alone miss "looks weird"; people alone are slow. We use both.

## 6. Decision rule (my proposal, change it if you disagree)

- **Pass:** median "would post" ≥ 4/5 on at least 7 of 10 clips, and no more than 1 clip flagged for closure problems by 2+ raters.
- **Close:** 3–4 median, fixable looking (artifacts at the mouth only). Worth trying the repair idea.
- **Fail:** below 3, or the model can't run on 8 GB at usable resolution. Then either change approach (rent a GPU once, different model class) or stop.

## 7. After the gate (only if it passes)

- **E1 Speech-weighted compute.** Use forced alignment (e.g. WhisperX or Montreal Forced Aligner) to tag audio as lip-critical / normal / pause. Three runs at equal average cost: uniform full steps, uniform few steps, weighted steps. Important constraint: these models denoise in chunks (LatentSync works on groups of frames), so the weight is per chunk, not per frame. **[assumption on the exact chunk size; check in code.]**
- **E2 Fix only what drifted.** Detect the worst chunk with the sync score, redo just that chunk (new seed or more steps), compare compute vs redoing the whole clip.
- **E3 Overnight batching.** Laptop version of the "leave it running overnight" idea: queue, checkpoint per chunk, log temperature and speed.

Phone port, thermal-aware scheduling and the product come after, and only if the phone's background limits are resolved (see section 9).

## 8. Prior art

Verified to exist:
- Speculative Decoding for Autoregressive Video Generation, arXiv 2604.17397 (draft + quality check).
- Video-T1, arXiv 2503.18942, ICCV 2025 (generate several, pick the best).
- TAPE, arXiv 2605.17837 (skip unimportant tokens).
- MuEx, arXiv 2510.06612 (Oct 2025; phoneme–viseme alignment, 12 languages).
- PD-GS, arXiv 2608.05218 (Aug 2026; fixes lip closure, but a per-person 3D Gaussian model, not our setup).
- PASE, arXiv 2504.05803 (phoneme-aware speech encoder for lip sync).
- MobilePortrait, CVPR 2025 (phone-speed avatars; no lip-sync scores found).
- LatentSync (ByteDance) and the open-source avatar benchmark above.

Novelty check: one search found **no** paper that gives more compute to p/b/m frames. Closest: TempoSyncDiff (adaptive step schedule, arXiv 2605.30230) and caching-based talking-head speedups. One search is not proof. Do a proper search before claiming this is new.

## 9. Parked: iPhone and cloud

- iPhone background GPU: Apple engineer said (Oct 2025) it's only on iPads; background AI jobs reported killed or 4–5× slower; nothing found on all-night foreground runs. Needs a real 8-hour test later. Base iPhone 17 has 8 GB RAM and no vapor chamber; Pro has 12 GB.
- Cloud price estimate (about €2–6/month at 6 videos/week) is **[assumption]**, based on GPU rental of roughly $0.35–0.90/h and a guessed 5 min per clip. Measure real clip time first.
- HeyGen Creator is about $29/month; sources conflict on tiers.

## 10. What I need to start

1. Laptop facts: OS, system RAM, free disk (`nvidia-smi`, and RAM/disk from your OS).
2. A 60–90 s reference video of one consenting person, front-facing, good light, mouth visible, plus the same person saying the 10 sentences.
3. HeyGen output for the same 10 scripts (for the blind comparison).
4. 5 people willing to rate clips blind.

Item 1 is done (see section 3). Item 2 is replaced by a free-licence stock clip, test only, never published or shown to clients. Item 3 and 4 are needed once clips exist.

## 11. Progress

- `harness/windows/setup_musetalk.ps1`: installs MuseTalk 1.5 and runs its own demo once, recording time and peak VRAM. Untested; first run will show what breaks (most likely `mmcv` on Windows).
