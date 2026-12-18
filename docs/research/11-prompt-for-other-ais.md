# Prompt for other AIs (copy everything below the line)

---

You are a creative research partner. I want unusual, lateral, well-argued ideas, not the obvious ones. Below is the full context of a research project, what we have already tried (with numbers), what failed, and what we want. Please read all of it before answering.

## 1. Goal
Make short talking-head videos (a presenter speaks new audio, in English and Spanish) **on one ordinary Windows laptop at near-zero cost** (RTX 2080 Super, 8 GB VRAM, 32 GB RAM, no paid cloud GPU, open weights only). Target use: small businesses (real-estate agents, physiotherapists, others) who need clips that look good to picky clients. This is research first, product later.
Three things must be right, in this order of importance for us now:
1. **Mouth quality**: the mouth region must not look blurred, smeared or waxy; teeth must look real; keep real-video detail. **This is our main unsolved problem.**
2. **Right lip shapes**: lips must close on B/P/M, open correctly on vowels, plausible teeth and tongue, also in Spanish.
3. Lips in sync with the audio (this is mostly fine already).
Speed does not matter much. Quality does.

## 2. Setup
- Base model: **MuseTalk 1.5** (one-step latent inpainting at 256 px: it masks the lower face, encodes with the Stable Diffusion VAE, a UNet predicts the new mouth latent from Whisper-tiny audio features, and the result is pasted back with a face-parsing mask).
- Also tried: **LatentSync 1.5 and 1.6** (ByteDance, diffusion, SyncNet loss). A cheap 8 GB setup (5 diffusion steps, 8-bit weights, mask-only paste-back, better encode) kept sync scores and gave about 4x fewer passes; eye sharpness recovered (0.47 to 0.87 of real) but **mouth sharpness stayed about 0.2-0.25 of the real video**. LatentSync 1.6 (512 px) gave a modest visual gain and is 2-3x slower.
- Footage: one adult presenter, about 13 minutes of talking footage (English and Spanish) for per-person experiments, plus 7 other real speakers (20 s each) and a 6-second stock face.

## 3. What we measured and learned (all one person's footage, one run each unless stated)
- **Sync scores (SyncNet)** are biased toward models trained on SyncNet (LatentSync); they miss mouth quality completely.
- **Lip closure on B/P/M** (our own metric, forced alignment plus MediaPipe lip gap, normalised depth, lower = closes more): real speakers about 0.14-0.45; MuseTalk about 0.75 (English) and 0.79 (Spanish); LatentSync 1.5 about 0.39 / 0.45. We first claimed Spanish was far worse; that was a **flawed metric and is withdrawn**; the closure problem looks similar in both languages.
- **Fine-tuning MuseTalk on one person (about 11 minutes) did not help by eye.** Run 1 "cheated": MuseTalk's crop reaches to the chin, so the crop shape leaks how open the mouth is, and the model learned that shortcut (scores up, real dubbing worse). We built a chin-free crop (E3): the shortcut disappears (with wrong audio the mouth correlation falls to about 0), but dubbing is only slightly better (follows the new speech 0.72 vs 0.69 untrained) and the mouth gets blurrier. A mouth-first training order (E5) = same as E3. Adding a **lip-sync judge (SyncNet) during training** (E4) gave the best timing and mouth opening (0.76) and the **blurriest mouth** (detail 0.09 vs 0.15 untrained). **In a blind side-by-side the owner preferred the untrained model.** Hypothesis: every training signal averages over mouth shapes and smooths; sync pressure makes it worse.
- **The image compressor (VAE) is not the main limit**: a real frame through the VAE alone keeps 0.77 of the real mouth sharpness; the models give 0.31-0.37. Most detail is lost inside the model.
- **Audio-only mouth-opening model** (tiny net, hears only the sound, predicts how open the mouth is): on the same person it matches the real mouth better (0.72) than MuseTalk's own mouth (0.63), levelling off at about 8 minutes of footage. Trained across speakers the earlier version only got 0.16-0.23. So audio holds more mouth information than MuseTalk uses, but it predicts opening only.
- **Real-mouth detail transfer (preliminary, owner has not judged it yet):** for each generated frame, take the fine-detail band of the real frame (same person, training footage only) whose mouth opening is closest, align it, add it inside the mouth mask. Sharpness score 0.31 to 0.61 at full strength. **But plain sharpening of the model's own mouth scored higher (0.78)**, so our sharpness score (Laplacian variance) is easy to game and cannot be trusted alone; the matched real mouth jumps between source frames (flicker risk). Eye test pending.
- **Withdrawn or corrected claims:** "Spanish closes lips far less", "small models barely move lips", "cheap setup gives the same quality" (only scores), "7x cheaper" (really 4x fewer passes at equal scores), "first fine-tune improved the model".
- **Metric reliability is itself a finding:** sharpness scores contradicted the owner's eye at least twice; closure counts per clip are noisy (5-20 events); a first script-difficulty test (12 clips) was invalid and was redone with 240 matched clips.

## 4. Levers we have thought of (mostly untested)
Script wording with fewer lip-closing sounds (and per-language word choice); short on-camera exposure with cutaways; cut rhythm; shifting the audio instead of the video (MuseTalk seems about 80 ms off); mouth damping (shrink the mouth motion toward a calm mouth; the presenter has small lips and little opening, which may be easier); picking presenters with small or less mobile mouths; template/word-bank approach (record fixed phrases of the real person once, let the AI only generate the slot words, splice); teeth/mouth transplant from real footage; a per-person mouth restorer trained on his real mouth; mouth-zoom retraining (mouth-centred crop to get 2-3x the pixels); decoder-only VAE fine-tune; lips-weighted losses; a "taste model" trained on the owner's ratings.
Ideas from a literature scout (claims partly unverified): newer models (HighSync, FlashLips-style losses, RGOR-style real-mouth conditioning, large 15-28 GB video models that do not fit our 8 GB).

## 5. Constraints and rules
8 GB VRAM, EUR 0 budget, Windows, no paid GPU. Open weights with a licence that allows at least research. I am not a hands-on coder: ideas must be testable by an AI agent running scripts. Everything must be testable with a cheap experiment, and our own standard is: a written pass rule before running, at least 30 items per condition, matched conditions, controls (untrained baseline, wrong-audio), and **the owner's blind eye is the final judge** for how it looks.

## 6. What I want from you
Be lateral. Think outside lip-sync papers: animation and game production tricks, speech science and phonetics, video codecs, perception and attention (what viewers do not notice), film editing, puppetry and rotoscoping, face restoration, hybrid real-plus-generated pipelines, per-person capture sessions, product shaping that removes the hard problem, anything from another field that would transfer.
Give me **10 ideas**, ranked by expected payoff on **mouth quality** within 8 GB. For each: (a) the idea in two sentences, (b) why it might work (mechanism, not hype), (c) a **cheap test (under 2 hours) with a numeric pass rule** and a control, (d) the main way it could fail, (e) sources (name, year, link) and tag each factual claim **[verified: you read the primary source]** or **[unverified]**. Do not invent papers or repos; say "not sure it exists" instead. Include at least **3 ideas that are not about training a new model** and at least **2 that change the product or the script, not the model**. End with the 3 ideas you would try first and the 3 that look attractive but are probably traps.
