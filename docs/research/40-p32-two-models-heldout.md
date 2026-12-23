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

## Results so far (31 of 31 clips generated and scored, no failures; one run per clip)
- Rule 1 (eye, decides): OPEN. 14 blind pairs sent to the owner (`ai-video-work/review/p32_two_models/`, keys private). 5 faces: 3, 3, 3, 3, 2 pairs, no footage window twice.
- Rule 2 (sync, supporting): MET. LSE-C 6.77 against 4.98, +1.79 (95 % +1.04..+2.67), higher on 28 of 31 clips. LatentSync was trained with a SyncNet loss, so part of this may be the score favouring it.
  en_kendra gains almost nothing (+0.15).
- Rule 3 (copying): MET, but not by much. Similarity to the original mouth 0.39 against 0.23, +0.16 (95 % +0.06..+0.27, limit 0.20, and the interval goes over it). Highest on en_sudha (+0.29).
  So LatentSync does lean on the old mouth more than ours; every sync claim must say so.
- Rule 4 (reported): lip lightness changes 0.85 per frame against 0.69 (ours) and 0.65 (real), so `ls` flickers about 23 % more than ours.
- Mouth opening (90th percentile, share of mouth width): `ls` 0.16, ours 0.21, original footage 0.20 (different words). Lips closed: 24 %, 14 %, 19 % of frames.
- Spanish: 4 clips only, 6.70 against 4.72; too few for a claim.
Files: `results/round3/p32_sync.csv`, `p32_sync.json`, `p32_lips.csv`; scripts `harness/product/seam/p32_render.py`, `harness/eval/p32_lips.py`, `harness/overnight/run_p32_score.sh`.

## Owner's answers (2026-12-23), key opened after they were saved (`results/round3/p32_eye_answers.csv`)
- Rule 1 MET: LatentSync picked in 10 of 12 decided pairs (two-sided p = 0.039). Pairs 8 and 10 (en_sudha) called "horrible overall", both sides, blamed on the footage; not counted. No fault named that only `ls` had.
- By face: en_william 3 of 3, en_kendra 3 of 3, en_omar 2 of 2, en_sudha 1 of 1, presenter 1 of 3. So on the presenter our package was preferred 2 of 3.
- All four rules are met, so by the written rule LatentSync is the better base AS TESTED. The second question (fits the speech better?) was not answered.
- Owner's remark on pairs 1-6: they saw "an overlap of the lips"; without it, at the same lip movement, that side would win (pair 1 named: it would flip to ours). This leads to doc 41.
- One rater, one run per clip, tuning faces.
