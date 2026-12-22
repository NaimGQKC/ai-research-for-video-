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
