# Project: local talking-head video research

Goal: prove (as research) that short talking-head clips can be made at near-zero cost on the user's own hardware, good enough for picky clients (real estate). Product comes last. Read `docs/research/01-quality-gate-plan.md` first.

## How to work with this user
- Short answers, simple language. Explain any jargon in a few words.
- Budget is EUR 0: laptop only (Windows 11, RTX 2080 Super 8 GB VRAM, 32 GB RAM, ~38 GB free disk). No paid GPU rental.
- The user gave freedom to decide and run things. Be strategic with tokens; don't ask for things you can find out yourself.
- The user is not hands-on. Run commands yourself (this session runs locally on their laptop, in PowerShell).

## State (2026-12-15, updated late evening)
- DONE: MuseTalk 1.5 installed, runs fp16 on GPU. 10-sentence test run on a stock face; SyncNet scores + timing in `docs/research/02-musetalk-results.md`. Blind rating sheet built in `%USERPROFILE%\ai-video-work\blind_mt15\sheet` (needs the 5 volunteers; key in KEY_private.csv). Next: LatentSync 1.5 on the same 10 sentences, then compare.
- BLOCKED (disk): `harness/windows/setup_latentsync.ps1` is fixed up for Windows (mediapipe 0.10.18, av 12.3.0, copies instead of symlinks) but the install ran out of disk. C: is 98% full (about 9.9 GB free after clearing pip/conda caches; LatentSync needs about 16 GB: ~6 GB env + ~8 GB weights). Needs the user to free about 10+ GB (or point the env/weights at another drive). Add `--no-cache-dir` to pip calls when rerunning. Do not delete user files.
- git push triggers a GitHub sign-in popup that never completes: do NOT retry pushes; commit locally and push once at the end.

## Direction change (2026-12-16)
- User: this is RESEARCH first, not a product. Blocker = lips (user says MuseTalk lips are unacceptable, Spanish worst; video/identity fine). Question to answer: why do small models fail at lips and can a small model be made to get them right (closure on B/P/M, articulation, teeth, Spanish)?
- Built `harness/eval/closure_metric.py` (closure rate, articulation, env corr). Findings in `docs/research/05-lip-failure-measurements.md`: Spanish closes lips on ~7% of B/P/M vs ~42% English; voice changes sync score but not closure. Landscape: `03-...`; voice cloning / product shape: `04-...`.
- Needed from user: real speech video WITH audio (EN+ES, own face or consenting person) to calibrate the metric; free ~10 GB disk for LatentSync 1.5.
- Next: calibrate metric, LatentSync 1.5 on same yardstick, then LoRA fine-tune idea with bilabial-weighted loss.

## State after the overnight run (2026-12-16) - read docs/research/07-overnight-results.md
- LatentSync 1.5 at 5 steps (not 20), 8-bit weights, mask-only paste-back and a better final encode keeps sync/closure and restores eye sharpness (0.47 -> 0.87 of real); peak GPU memory 2-3 GB, with 4x fewer refinement passes. Guidance 2.0 beats 1.5 on sync and closure. Half frame rate costs Spanish sync. Frames-per-chunk < 16 hurts sync. Audio-to-mouth-opening regression from audio alone (little data) is weak.
- LatentSync 1.6 (512 px) installed in conda env `latentsync16` (profile via `harness/eval/profile_latentsync.py`, env LS_CONFIG/LS_CKPT, run from `ai-video-work\LatentSync16`): fits in 8 GB, modest visual gain, 2-3x slower.
- Everything is in results/ledger.csv (one row per run). Nothing has been pushed to GitHub (push popup problem): commit locally only.
- Still needed from the user: whether LatentSync clips look above 5/10 by eye; blind ratings with the 5 volunteers.

## Journal and planning (2026-12-16)
- Keep `docs/JOURNAL.md` up to date (plain language, for a future paper): every key experiment, human rating and withdrawn claim.
- User's review: LatentSync teeth look strange; MuseTalk about 5/10; computer voice sounds fake. Do not launch new research until the plan in the journal is agreed.

## Fine-tune run 1 (2026-12-16) - read the end of docs/JOURNAL.md
- Scores improved on a paired test but real dubbing got worse: MuseTalk's chin-based crop leaks mouth opening. Always check wrong-audio and dubbed-video results.
- Chin-free crop code is written but never run (`harness/finetune/rebox.py`, then `train.py`, `evaluate.py`, `dub.py`). Do not start training until the user says so.
- Laptop throttles the CPU after a critical-battery sleep; training then runs about 2x slower.

## State before that (2026-12-15)
- Plan written: gate = lip-sync a real/stock clip with MuseTalk 1.5 first, then LatentSync 1.5. Test = 10 sentences (EN/ES) in the plan doc.
- `harness/windows/setup_musetalk.ps1` installs MuseTalk 1.5 and runs its demo with timing and peak VRAM. Its first run failed on a conda-path bug (fixed). Rerun it and fix whatever breaks next. Install lives in `%USERPROFILE%\ai-video-work`.
- Same install was done on a Linux CPU box; these fixes are already in the script: numpy==1.23.5, setuptools==69.5.1, chumpy --no-build-isolation, download weights one file at a time (multi-file `--include` was unreliable), mmcv has a prebuilt Windows wheel (cu118, torch 2.0, py3.10).
- Facts from that run: `scripts.inference` has a `--use_float16` flag (use it on the 8 GB card); it falls back to CPU if no GPU; it extracts face landmarks for EVERY frame of the input video even if the audio is short, so trim the video to the audio length to save time.
- Not yet verified: any quality result, any GPU timing, Spanish performance.

## Next steps
1. Get the setup script to finish and the demo to run on the GPU. Record seconds and peak VRAM.
2. Build the 10-sentence test: audio via edge-tts (free) or Windows voices, stock face clip (test only, never publish or show to clients), run MuseTalk on each, log time/VRAM.
3. Make a blind comparison sheet for 5 raters (user has 5 volunteers) and compute lip-sync scores.
4. Apply the pass/fail rule in the plan. Only then try: speech-weighted compute per chunk, and re-running only the bad chunk.
5. Phone/cloud/product are parked.

Commit and push work to the branch you are on. Do not open a pull request unless asked.

## Round 2 finished (2026-12-18) - read the end of docs/JOURNAL.md
- All of E1-E5 tried. E2 passes; E3 marginal; E5 = E3; E4 best at following speech (+0.07) but blurriest mouth (batch 2, 6000 steps: batch 4 spills past 8 GB). The owner's eye decides: blind clips in `ai-video-work\review\sbs` and `review\offset` (keys private). Numbers in `results/round2/`.
- Scripts for unattended runs: `harness/overnight/` (guard.py freezes a job at 87 C). In Git Bash, Windows python needs `C:/...` paths in NAME=weights,file arguments with `MSYS_NO_PATHCONV=1`; give background jobs `< /dev/null`; set `PYTHONUTF8=1`; set `PYTHONPATH` to the MuseTalk folder for the judge.
- Not yet run: mouth restorer, mouth-zoom retrain, taste model, reference/shot-size tests, larger physio script set. Nothing new without the owner's go.

## Round 3 plan (2026-12-18) - owner agreed the direction, rules now binding
- Owner's blind pick: untrained MuseTalk beat all fine-tunes (E3/E4/E5) on the English clip. Core problem is MOUTH QUALITY (blur), not sync. Do not fine-tune further without a new reason.
- Read `docs/RESEARCH_RULES.md` (binding: pre-registered pass rules, >=30 items per condition, matched conditions, no looped footage, controls, independent audit before and after) and `docs/research/10-round3-protocol.md` (script lever, timing shift, face choice + mouth damping, cross-person audio-only model). Scout report: `docs/research/10-scout-report.md` (when finished).
- The round-2 physio clips and offset clips are NOT valid evidence (looped 6 s face, tiny counts).


## Master report (2026-12-18)
`docs/RESEARCH_REPORT.md` is the file the owner uses for LinkedIn posts and papers. After every test: add a dated line to its section 9, update the claims table (section 7), and put any withdrawn claim in section 8. Standing baseline by eye: mild time-smoothed sharpening of MuseTalk's own mouth. Current lead: replace the generated mouth with a real one chosen from the person's own footage (P7a clearly crisper, but halo and twitching; P7b running). One GPU job at a time; never suspend GPU processes by hand.

## Round 3 outcome (2026-12-18, late) - read docs/RESEARCH_REPORT.md
- Win by the owner's eye: MuseTalk's OWN mouth pasted with a TIGHT mouth-only mask onto the real frame (`harness/product/tight_inference.py`, crop-level test `harness/finetune/tight_paste_eval.py`) beats MuseTalk's usual lower-face paste-back; mild sharpening on top = no clear difference. Real-mouth library methods (P5-P7) not needed for the main gain. Full-size 10 s: 240 s total (core UNet 17 s; landmarks 96 s and paste 83 s not optimised). Novelty: tight paste is a known pattern (`docs/research/13-novelty-check.md`).
- Next: owner's verdict on `review\full10_pair.mp4` (key KEY_full10_private.csv), then optimisation phase (cache landmarks/latents per person, paste on face region only, GPU encode), teeth/chin checks, more faces.

## 2026-12-21 session (owner away at lunch, told me to keep testing) - read the end of docs/JOURNAL.md
- Lit review done: `docs/research/15-literature-review.md` + `lit/`. FlashLips = no code; Lip Forcing 14B needs 37-50 GB (owner decided: NOT pursuing it, no rented compute, EUR 0). Tight mouth mask is published (UniSync); safe claim = "no-training fix for MuseTalk 1.5 + human test". Spanish-gap claim stays WITHDRAWN.
- Sync: SyncNet offset +1 frame everywhere; tight paste lowers confidence (4.65 vs 6.32 on 10 s). Silent-audio test: no source-mouth copying. P12 (reference frame decides closure?) = negative.
- Faster pipeline: `harness/product/tight_fast.py` (cache + ROI paste, 43 s for 5.5 s clip warm). Batch/sweep: `harness/product/tight_batch.py`.
- Running: P13 mask-margin sweep (`docs/research/18-p13-mask-margin-sweep.md`, `harness/overnight/run_p13.sh`, log `ai-video-work/p13_master.log`). Clips are 3 s from now on (owner's request). Owner cares about "feels real" by eye more than the closure metric.
- Plan for learning from FlashLips at small scale: `docs/research/16-mini-flashlips-plan.md` (T1 more references, T2 lips-vector predictor, T3 scaling study). Not started.
- Windows gotchas: when a Windows python is called from bash with MSYS_NO_PATHCONV=1, ALL paths passed to it (also inside guard.py ... -- cmd) must be `C:/...`.
