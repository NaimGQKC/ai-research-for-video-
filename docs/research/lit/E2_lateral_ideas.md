# E2 - Lateral idea bank (sidestep the lip problem)

Date 2026-12-21. Web search only; I did NOT open full papers. Evidence tags: [snippet] = search-result summary only (treat as unverified); [inference] = my reasoning; "none found" = I searched and saw nothing. Nothing was run or installed. Cost = on the 8 GB laptop. Rules from `docs/RESEARCH_RULES.md` still apply (>=30 items/condition, pre-registered pass rule) - the pass rules below are sketches.

Metrics we already have: SyncNet (LSE-C/D), closure rate on B/P/M, flicker/jerk, owner/blind eye.

## A. Reverse the direction (change audio/script, not the mouth)

**A1. Duration-matched TTS to a fixed performance.** Idea: when re-voicing existing footage (or a rehearsal take), fit TTS phrase timing to the original speech/pause pattern so real lip motion stays plausible. Why: removes most generation. Prior art: VideoDubber, joint translation+duration, prosodic alignment, DubWise, PS-TTS [snippet]; they target dubbing sync, not "keep the real mouth". Test: 10 own sentences recorded on camera; re-voice with TTS fitted to original phrase boundaries; compare LSE-D of unmodified video vs MuseTalk. Pass: LSE-D <= MuseTalk and blind pick >= 50%. Cost: low, CPU TTS. Risk: real mouth shapes still mismatch phonemes (human dubbers match visemes only ~12% of the time [snippet]); looks like bad dubbing.

**A2. Script rewriting with a generate-and-rank loop.** Idea: LLM makes N paraphrases of a sentence; render each cheaply (small clip); keep the one with best SyncNet/closure. Why: some word sequences are easy for the model. Prior art: IWSLT 2024 reranks translations by LSE-D and CER [snippet]; a patent describes per-candidate lip-sync scoring [snippet]; the exact "rewrite then re-render then pick" for a small local model: none found. Test: 30 sentences x 4 paraphrases; metric = closure rate and LSE-C of best-of-4 vs the first. Pass: +0.5 LSE-C or +10 pts closure with meaning kept (human check). Cost: 4x render time (core UNet ~17 s per 10 s clip, so affordable). Risk: copy drift; needs script control (fine for realtor scripts).

**A3. Bilabial-friendly lexicon.** Idea: a swap list (Spanish/English) that avoids hard patterns (fast B/P/M clusters, rounded-vowel strings) where our closure fails. Why: our data say Spanish closes ~7% of B/P/M vs ~42% English. Prior art: viseme-aware MT constraints (Saboo & Baumann 2019) [snippet]; for generator-weakness-aware lexicon: none found. Test: measure closure per phoneme context on our existing 360 clips, then build the list; rewrite 30 sentences. Pass: closure +10 pts. Cost: analysis only, free. Risk: awkward copy.

**A4. Pause insertion and slightly slower speech.** Idea: add 80-150 ms silences before bilabials/phrase ends, and slow TTS 5-10%. Why: the model gets more frames per phoneme and the mouth rests closed in silence (closed-mouth silence is the easy case). Prior art: pause tokens in VideoDubber, speech-rate control [snippet]; effect on lip generators: none found (we found half frame rate hurts Spanish sync, so frame budget per phoneme matters). Test: same 30 sentences, rate 1.0/0.92/0.85; closure, LSE-C, naturalness rating. Pass: +5 pts closure with naturalness not lower. Cost: free. Risk: sounds slow; 3-10 s clips get longer.

**A5. Per-phrase rendering with natural gaps.** Render each phrase separately with 0.2 s silent mouth-closed lead-in/out and join with cuts (see D5). Why: silent frames are cheap and avoid leakage across boundaries. Prior art: none found. Test: compare whole-clip vs phrase-split. Pass: flicker/jerk equal and LSE-C >= baseline. Cost: low. Risk: visible cut rhythm.

## B. Concatenative / unit selection (Video Rewrite style)

**B1. Triphone/viseme-unit library from the person's footage.** Idea: forced-align 2-5 min of the person; store 80-250 ms units; pick by target phoneme context with a cost; blend with modern seam handling. Prior art: Video Rewrite (Bregler 1997: reorders mouth images by triphone, ~1700 triphones from 8 min of video) [read via snippet]; Ezzat prototype mouths [snippet]; MemFace/SyncTalkFace retrieve patches from the person's own video [snippet]. Our P5-P7 is a relative. Test: Spanish + English sentences; measure unit coverage first. Pass: >=70% of target triphones have an exact unit; owner prefers over tight-paste on >=60% of 30 pairs. Cost: low GPU (retrieval + paste). Risk: twitching/halo (already seen), identity drift across takes.

**B2. Phrase-level library for repeated copy.** Real-estate scripts repeat ("two bedrooms", "sea views"). Record real phrases once, reuse whole. Why: zero generation = real quality. Prior art: none found specific; generic concatenative TTS idea [inference]. Test: count phrase repetition in 20 listing scripts. Pass: >=30% of words covered by recorded phrases. Cost: free. Risk: voice must match (so use own voice clone consistent across).

**B3. Hybrid: unit where it exists, generate otherwise, cross-fade at phoneme boundaries.** Why: use the best of both; fallback only on gaps. Prior art: IPTalker aligns best reference mouths then warps [snippet]. Test: coverage-gated blend; LSE-C plus flicker. Pass: no flicker rise >10%, better blind pick. Cost: low-medium. Risk: seam mismatch in lighting.

**B4. Audio-embedding nearest-neighbour retrieval (no phoneme labels).** Use SyncNet audio embeddings (we have SyncNet) to retrieve real mouth crops whose visual embedding is closest to target audio embedding; smooth with DTW/Viterbi. Prior art: audio-lip memory in SyncTalkFace [snippet]; SyncNet-embedding retrieval for a talking-head patch bank: none found specific. Test: 100 s footage bank; held-out sentence; LSE-C. Pass: LSE-C within 0.5 of MuseTalk with sharper mouth (Laplacian variance). Cost: low. Risk: bank is small; mouth continuity.

**B5. Warp the retrieved mouth toward landmark targets.** Retrieve then warp (IPTalker-like) to reduce coverage need [snippet]. Cost: medium (needs warping net or TPS). Risk: warp artifacts in teeth.

## C. Lip patching (keep real, fix the bad bits)

**C1. Segment gating by SyncNet confidence.** Idea: for re-voiced footage, score each 0.5 s window of real mouth vs new audio; keep real where confidence is high; regenerate only low-confidence windows. Prior art: JUST-DUB-IT/X-Dub regenerate everything; per-segment SyncNet gating: none found [snippet]. Test: re-voiced 10 clips; share of frames kept real; blind pick vs full regeneration. Pass: >=40% frames kept and no visible switch (flicker unchanged). Cost: low. Risk: SyncNet confidence is noisy and English-centred; switch artifacts.

**C2. Closure-only patching.** Detect B/P/M frames via forced alignment, check closure with our closure metric, and only patch frames where closure failed (paste a real closed-lip crop or re-roll those 3-6 frames). Why: closure is the most visible defect. Prior art: none found. Test: closure rate before/after; blind. Pass: closure from ~7% to >=40% (Spanish) with owner "no worse". Cost: low. Risk: closed patch must match lip colour/pose; jerk at patch edges.

**C3. Flow-warped patch blending in time.** Blend patch boundaries over 3-4 frames using optical flow of lips. Prior art: temporal compositing in D7 doc (see that file); not re-searched. Cost: low. Risk: ghosting.

## D. Shot design (hide weakness)

**D1. Wider shot / vertical crop with mouth small.** Mouth is ~40 px in a 1080-wide frame, so blur is below visible threshold on a phone. Test: same clips at mouth width 120/80/50 px; blind rating of "believable". Pass: rating >= 7/10 at threshold size. Cost: free. Risk: loses intimacy; no prior art needed [inference].

**D2. Occluders (microphone, hand-to-chin, lapel mic, scarf).** Mic windscreen hides lower lip. Why: removes the hardest region. Risk: cover-ups look odd for realtors; MuseTalk mask area is chin region - leakage rules need check.

**D3. Three-quarter / slight side view.** Closure and teeth less visible on one side. Prior art: none found; most lip-sync models degrade on profile [inference]. Test needs footage in 3/4; check landmark failure rate. Risk: model quality drops on non-frontal.

**D4. Cutaway/B-roll over hard words.** Presenter audio continues over property B-roll; presenter on screen only for easy phrases (greeting, sign-off). This is how real realtor videos are cut anyway [inference]. Test: auto-pick on-screen segments by predicted closure risk; blind rating of the whole clip vs always-on-camera. Pass: preferred >=60% and cost nothing in GPU. Cost: very low; this cuts GPU time too. Risk: user wants talking head throughout.

**D5. Jump cuts / speed ramps at phrase boundaries.** Hides re-sync seams and timing drift. Risk: style.

**D6. Captions / kinetic text and lower-thirds drawing the eye.** Eye-tracking literature suggests captions pull gaze [inference, no search]. Test: gaze not measurable here; use blind rating with and without captions. Cost: free.

**D7. Platform-matched softness.** Add film grain/slight blur to whole frame so mouth softness is consistent with the rest (the issue is mouth sharper/softer than face). Prior art: none found. Test: the "softness mismatch" ratings; Pass: >=60% prefer. Cost: free.

**D8. Slow push-in/handheld camera motion.** Motion masks small mouth jitter. Risk: re-framing adds blur; mouth tracking must be per-frame already.

## E. Generation tricks

**E1. Best-of-N with an automatic judge.** Different seeds (LatentSync) or different guidance, keep best SyncNet + closure + sharpness score. Prior art: best-of-N for lip sync: none found; SyncNet used as training reward (Lip Forcing, LatentSync) [snippet]; AV-HuBERT-based alternatives to SyncNet exist (AVSu/AVSm/AVSv) [snippet]. Test: N=4 on 30 clips; judge vs human agreement on 30 pairs. Pass: judge-picked beats random by >=60% in blind test. Cost: Nx time; LatentSync 5 steps affordable. Risk: judge gaming; SyncNet unstable and English-centred.

**E2. Per-phoneme candidate re-rolls.** Re-roll only 8-16-frame chunks around failed closures (LatentSync chunk sizes <16 hurt sync, so use >=16). Prior art: none found. Pass: closure +10 pts at <1.5x time. Cost: low. Risk: chunk seams.

**E3. Resolution split.** Re-run the mouth crop at 2x (upsample + second pass or LatentSync 1.6 512 px) only on a tight mouth box. Prior art: Wav2Lip Studio/UHQ mouth-only upscale and GFPGAN/CodeFormer post-process [snippet]; CodeFormer judged better than GFPGAN there (anecdotal) [snippet]. Test: Laplacian sharpness, ArcFace identity, blind. Pass: owner picks sharpened >=60% without halo. Cost: medium (extra pass). Risk: restorers invent teeth.

**E4. Test-time closure guidance.** Use a differentiable closure detector (lip gap from landmarks) as guidance during denoising for B/P/M frames. Prior art: SyncNet used in training (LatentSync) [snippet]; test-time closure guidance: none found. Cost: high (needs gradients through VAE on 8 GB). Risk: engineering heavy. Rank low.

**E5. Audio pre-processing.** Denoise, loudness-normalise, trim/add 0.3 s leading+trailing silence, 16 kHz clean TTS. Prior art: none found specific. Test: 30 clips, with/without; closure, LSE-C. Pass: any metric +, none worse. Cost: free. Risk: small effect.

**E6. Temporal post-filter on the mouth only.** Light temporal smoothing/denoising (already seen: sharpening gave no clear gain). Cost: free. Risk: no gain, may soften.

**E7. Silent-frame handling.** For silence frames, replace generation with the reference closed-mouth frame (copy real). Why: avoids leakage (silent-audio leak test already exists). Prior art: none found. Pass: flicker down, no LSE change. Cost: free.

**E8. Weaker/negative guidance toward "open mouth".** LatentSync guidance 2.0 beat 1.5 already; try negative audio (silence) CFG. Prior art: not searched beyond CFG note. Risk: low.

## F. Per-person asset tricks

**F1. 10-20 s guided capture routine.** Script covering all visemes: bilabials, f/v, rounded vowels, smile, teeth, tongue (th/l), closed rest; both languages. Builds a mouth/teeth bank used by B1/B4/C2/E3. Prior art: Video Rewrite needs 8 min [snippet]; 10-20 s capture: none found. Test: bank coverage metrics. Cost: free. Risk: small bank.

**F2. Reference-frame curation.** Pick the reference with neutral closed mouth and good teeth. P12 reference test was negative for choice effects, so do it only as hygiene.

**F3. Lighting/background check.** Auto-reject faces with harsh shadows on lower face, beards, heavy glasses. Cost: free. Risk: none.

**F4. Teeth bank.** Real teeth crops composited under generated lips only when mouth open (see I2).

## G. Distribution tricks

**G1. Output 720p/540p.** Platforms recompress anyway; render the face crop at the final size so the 256-px mouth is not upsampled much. Test: encode at platform-like CRF and compare blind. Pass: no difference at 720p vertical. Cost: saves compute. Risk: client wants 1080p.

**G2. Extra bitrate on the mouth.** FFmpeg `addroi` filter exists with negative qoffset for better quality, but takes a fixed rectangle, so per-frame boxes need a script; offsets applied with AQ off in one 2018 patch description [snippet]. Test: SSIM/Laplacian on mouth after upload simulation. Cost: free.

**G3. 25 vs 30 fps.** 25 fps native for the model gives fewer frames to correct and avoids resampling (we have +1 frame offset). Cost: free.

**G4. Vertical safe zones.** Keep mouth out of UI-covered areas and place captions near the chin to hide the paste seam. Cost: free.

## H. Research-meta tricks

**H1. Proxy judge validated by few humans.** Combine SyncNet, AV-HuBERT metrics, closure, sharpness into a score; validate on the 30-pair human ratings we already have. Prior art: AV-HuBERT-based metrics claimed more stable than SyncNet [snippet]; correlation with humans not shown in what I saw [snippet]. Pass: Spearman >=0.6 with blind picks. Cost: free-low.

**H2. Distil MuseTalk + tight paste into a smaller student.** Prior art: Lip Forcing, ComplexSync, SyncAnyone distil bigger teachers to few steps [snippet]; MuseTalk is already one step; self-distillation of MuseTalk+paste: none found. Gain small since core UNet is only 17 s; the slow parts are landmarks and paste. Rank low.

**H3. Mouth-only refiner trained on pipeline pairs.** Input: tight-paste output mouth; target: real frame of the same person (we have real video, so pairs exist, as a self-supervised sharpen). Prior art: restorers (CodeFormer) [snippet]; per-person refiner: none found. Risk: our fine-tune rounds already hurt real dubbing via chin leakage, so keep chin-free input. Cost: medium (6000 steps batch 2 fits). Do not start without owner go (CLAUDE.md).

**H4. Cheaper eval: 10 items per pair first screen, 30 for decisions.** Meta rule; keep to RESEARCH_RULES.

## I. Wild ideas

**I1. Phoneme sprites with learned warping.** Ezzat/Poggio morphing between viseme images [snippet]; Cost: medium. Risk: uncanny, interior-of-mouth novelty needs 2 warps [snippet].

**I2. 2.5D mouth rig from landmarks.** Landmark-driven lip mesh + person texture atlas (3D mesh + atlas pipeline exists, arXiv 2106.04185 [snippet]). Cost: high build. Risk: teeth/tongue texture.

**I3. Face-mesh re-render of lips only with texture from footage.** Same family as I2; patents exist [snippet]. Skip unless B1 shows coverage.

**I4. Text-to-viseme prior then real-mouth bank for the rest.** Use script phonemes to schedule closures a priori (closure at B/P/M) and force them via C2. Prior art: none found. Cost: low.

## Top 10 to test first

| # | Idea | Gain | Cost | Risk | Why |
|---|------|------|------|------|-----|
| 1 | D4 B-roll cutaways on hard words | high perceived | very low | low | no GPU, hides failures, normal realtor style |
| 2 | C2 closure-only patching | closure (known weak) | low | medium | targets the visible defect with existing metric |
| 3 | E1 best-of-N + judge (with H1 validation) | LSE-C, sharpness | Nx time | medium | uses existing metrics; generic gain |
| 4 | A2 script rewrite + rank | closure | low-med | low | needs only script freedom |
| 5 | A4 pauses / slower rate | closure | free | low | one afternoon test |
| 6 | D1 mouth-size sweep | threshold of "believable" | free | low | tells us how good is good enough |
| 7 | B4 SyncNet-embedding retrieval bank | sharpness | low | medium | extends P5-P7, no labels |
| 8 | G1/G3 output size and fps matching | free quality | free | low | removes resampling blur and offset |
| 9 | E3 resolution-split mouth pass | sharpness | medium | medium | known blur cause (256 px) |
| 10 | A3 bilabial-friendly lexicon from our 360-clip data | Spanish closure | free | low | data already exists |

## Do NOT pursue (for now)

- E4 test-time closure guidance: gradients through VAE on 8 GB, high engineering, no prior art to lean on.
- H2 distillation of MuseTalk: core UNet already 17 s of 240 s; bottlenecks are landmarks/paste.
- I2/I3 full mesh/texture rigs and I1 sprites: large build, uncanny risk; B1 covers the same ground cheaper.
- More fine-tuning of MuseTalk: owner picked untrained model; chin leakage.
- D6 eye-tracking claims: no way to measure; use blind ratings only.
- Lip Forcing optimisation: too big (OmniAvatar-based 1.3B teacher, H100 numbers) [snippet].
- A1 as a product claim: human dubbers match visemes rarely; real mouth with new audio looks like bad dubbing.
