# Ideas from three other AIs: what we take, what we park (2026-12-18)

Three AIs got `11-prompt-for-other-ais.md`. All their claims are second-hand: a claim is only [verified] if I checked the source myself (I have not; the 2026 arXiv items in particular are unchecked). One AI also sent a small kit (`Mouth_Quality_Pilot.zip`, kept in `ai-video-work/other_ai_zip`): a donor-path selector (read, benign, ideas reused, code not run) and a blind-review web page that needs 150 files (not used).

## What all three agreed on (strongest signal)
1. **Pick a sequence of real mouths, not the nearest frame each time** (Video Rewrite 1997, Video Textures 2000, Face2Face 2016, game "motion matching"). Our own P5 shows why: the matched donor changes between distant source frames on ~90% of frames (flicker risk). -> **P6, running.**
2. **Treat teeth as a rigid real asset** (Synthesizing Obama 2017: real teeth detail added into the teeth area, compared against plain sharpening). -> **P7**, after P6 (needs a teeth mask; start with upper teeth only).
3. **Stop trusting the Laplacian sharpness score** (plain sharpening beats real detail on it). Two of them want a reference-based score (DISTS) fitted to the owner's blind choices. -> **P8**: needs ~60-80 owner clicks and a small model download (asks the owner first).
4. **Traps**: another fine-tune with a sync judge, squeezing 10-18 GB models onto 8 GB, generic face restorers as the fix, a giant word bank.

## Taken as extra tests (not started before P1/P6 results)
- **E4 as puppeteer** (use the fine-tune with best sync only to drive the real-mouth retrieval, never show its pixels): cheap once P6 works.
- **Pose-matched reference inside MuseTalk** (change which real frame is the "reference" half of the UNet input; no training): P9. One AI read MuseTalk's VAE code and says the UNet input is masked latents + reference latents.
- **Closure repair with real closing gestures**, **skip rule (keep original mouth when it already fits)**, **MuseTalk-output-to-real lookup table**: parked, ideas for after P6/P7.
- **Product-side**: cutaway edits placed at risky moments, templates of real clips + AI voice over B-roll, scripts chosen to match what he already recorded well, smaller face in frame. These change the product, not the model. Parked until the mouth research says what is possible (our P1 script test is the research version of the script idea).

## Disagreements
- CodeFormer-type restorer: one AI says test it, two say trap. Plan: at most one control arm, never the headline.
- Audio shift: one AI says shift audio asymmetrically; this is already our P2.

## Caution about the sources
Specific numbers (VRAM, thresholds like "21/30") are proposals, not facts. Our own pass rules in `10-round3-protocol.md` stay in force.
