# MuseTalk 1.5 on the 2080 Super: first measurements (2026-12-15)

Setup: MuseTalk 1.5, fp16, Windows, RTX 2080 Super 8 GB. One stock face (Pexels clip 8048249, woman, 960x540, trimmed to 6 s; test only, never publish). Audio: the 10 plan sentences made with edge-tts (Aria EN, Elvira ES), 3.3-5.4 s each. All numbers below were **measured** here unless tagged.

## 1. It runs, on the GPU
- All 10 clips finished, exit code 0, no NaN/blank frames seen.
- Peak VRAM (nvidia-smi, whole GPU): 7.3-7.9 GB of 8.2 GB. It fits but with almost no headroom; no other GPU app can be open.
- fp16 vs fp32 on the same 8 s demo (cartoon) clip: fp16 194 s vs about 360 s (fp32, estimated from log timestamps). So fp16 is about 2x faster. Peak VRAM was about the same (the PyTorch allocator reserves what it can).

## 2. Speed
| | seconds per clip (wall clock) | audio length |
|---|---|---|
| EN (5 clips) | 217-264 s | 3.3-5.4 s |
| ES (5 clips) | 136-158 s | 3.9-4.8 s |

About 30-50 s of compute per second of video, i.e. **roughly 3-4 min per 5 s clip**. Caveat: the first 5 (EN) ran while I was also installing and testing other things on the same machine, so ES (about 2.5 min) is probably the cleaner number. Time includes about 6 s of face-landmark extraction on the input video and model load, which do not shrink with shorter audio.

## 3. Lip-sync score (SyncNet, official joonson/syncnet_python, CPU)
LSE-D = distance, lower is better. LSE-C = confidence, higher is better.

| clip | lang | LSE-D | LSE-C |
|---|---|---|---|
| s01 | EN | 7.36 | 6.75 |
| s02 | EN | 7.91 | 4.92 |
| s03 | EN | 7.52 | 6.34 |
| s04 | EN | 8.38 | 5.84 |
| s05 | EN | 9.16 | 4.91 |
| s06 | ES | 8.32 | 4.50 |
| s07 | ES | 9.16 | 4.25 |
| s08 | ES | 8.61 | 4.82 |
| s09 | ES | 9.16 | 3.93 |
| s10 | ES | 8.15 | 5.39 |
| **EN mean** | | **8.06** | **5.75** |
| **ES mean** | | **8.68** | **4.58** |

Calibration points: a deliberately wrong clip (video of s02 + audio of s07) scored **LSE-D 11.4 / LSE-C 2.5**, so the metric clearly separates bad from OK. Real talking video usually scores around D 7 / C 8 **[assumption from memory of papers, not measured: the stock clip has no audio, so I have no real-video baseline of my own]**.
Reading: English is in the "decent" zone, Spanish is clearly worse (average confidence 4.6 vs 5.8), close to half way to the broken clip. Every clip shows an offset of -2 frames (about 80 ms); one possibility is a small consistent lag in MuseTalk's output, not verified.

## 4. What I looked at by eye
Frame crops of s02: lips close on "B" and "p" (the known weak spot) and teeth show naturally; face, skin and background are the real clip. The mouth area is a bit soft. One clip, a handful of frames, not a verdict.

## 5. What this does NOT tell us yet
- **The decision rule in the plan is about people**, and no human has rated anything. Blind sheet is built (`harness/eval/make_sheet.py`; 10 clips plus 2 deliberately bad "attention check" clips). Needs the 5 volunteers.
- No HeyGen comparison (none provided), no LatentSync comparison yet.
- One face, one lighting, TTS voices rather than real speech, no p/b/m-specific scoring.
- Source clip shows the woman already talking; remaining real mouth motion may bleed through. A calmer (closed-mouth) source may give cleaner results.

## 6. Pre-verdict
Technically feasible on the laptop (runs, fits, ~3 min per 5 s clip). Quality is **not yet shown to be client-grade**: English sync is OK, Spanish is weak. Spanish is the likely first fail point for a Spanish real-estate market. LatentSync 1.5 install attempted but blocked by disk space (C: nearly full; needs about 16 GB, 9.9 GB free). Next: human ratings, free disk, then LatentSync 1.5 on the same 10 sentences.

Files: `results/musetalk15_sync_scores.csv`, `results/musetalk15_timing.csv`. Scripts: `harness/windows/run_musetalk.ps1`, `run_testset.ps1`, `harness/eval/score_sync.py`, `make_sheet.py`.
