# 40 - P32: LatentSync 1.6 (fixed) against our MuseTalk package, held-out (2026-12-22)

Question: should the slower model replace MuseTalk as the base for quality?
Arms: `pk` = MuseTalk 1.5 + package (doc 38). `ls` = LatentSync 1.6, 512 px, 20 passes, guidance 1.5, closed-mouth reference, seed 1247, mask-only paste (doc 39). Settings frozen.
Clips: the 32 held-out clips of P27 minus en_william_1 (tuning clip here) = 31 clips, 3 s, 5 faces, same footage window and same sound in both arms.
The faces are the ones used for tuning; the clips are not. So this says nothing yet about new faces.

## Rules (written before generating)
1. Eye (decides): 14 random blind pairs, sides shuffled, "which looks more real?". `ls` wins if sign test p < 0.05 with at least 10 decided pairs, and new faults on at most 2 of 14.
2. Sync, supporting only: LSE-C ls minus pk, 95 % interval (faces, then clips) above 0. LatentSync was trained with a SyncNet loss, so this score favours it and cannot decide alone.
3. Copying check: correlation over time of the lip gap with the ORIGINAL footage, both arms. If `ls` is above `pk` by more than 0.2 on average, the old mouth leaks and the sync claim is not made.
4. Flicker of lip lightness, ls against pk: reported.
Failures (no face found, crash) are counted and reported, not dropped silently.

## Amendment 1, after the design audit and before generating
- Bug fixed: in the last, shorter chunk of each clip the closed-mouth reference was looked up at the wrong place (affects the last 13 frames of the full-length P31 `ref` and `ref15` runs; those
  numbers stand as run, with this fault). Runs are now counted by frame.
- Blind pairs: stratified by face, and no footage window used twice; both sides built from the same original frames (LatentSync's raw faces pasted onto them), so encoding cannot give a side away.
  Two-sided sign test: with 14 decided pairs at least 12 wins are needed.
- Two questions per pair: which looks more real, and which fits the speech better.
- `ls` videos are cut to the length of `pk` (the pipeline adds 2 mirrored frames) before any scoring.
- Rule 2 uses the 95 % interval above 0 (`ci95`), not the older -0.10 flag. Rule 3 uses `harness/eval/silent_leak.py`-style lip-gap correlation on both final videos, and a failure
  now also blocks adoption, not only the sync claim.
- One seed: every statement is about one run per clip.
- 31 clips come from only 20 different footage windows (presenter: 15 clips, 4 windows).
