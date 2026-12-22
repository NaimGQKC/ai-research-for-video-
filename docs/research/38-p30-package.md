# 38 - P30: all mouth fixes together (2026-12-22)

Package `pk` = s7 + wider corners (k10, doc 35) + lip colour (sk5, doc 37) + mild detail: two-band sharpening, gain 1.0, limited to 18 grey levels, plus fine grain
as strong as on the person's own cheeks (`harness/product/seam/detail.py`).
Detail settings tuned by my eye on enph05hb, en_omar_3, en_kendra_1, en_sudha_2, es_marta_0. Lip detail went from 0.07-0.20 of the real lips to 0.23-0.64. Gain 2.0 looked artificial on en_omar.

Why a package, against our one-change rule: the owner has little time for eye tests, and what we need to know is whether to switch the whole set on.
Limit: a win or loss cannot be pinned on one of the fixes. The P27 and P29 videos remain for that.

## Rules (written before the held-out run; settings frozen)
Clips: the 29 of doc 37 (one short of 30; same five faces as tuning).
1. Sync: LSE-C pk minus s7, lower 95 % bound (faces, then clips) above -0.10.
2. Flicker of lip lightness: pk / s7 median at most 1.2, no clip above 1.5.
3. Eye: 14 blind pairs, s7 against pk. Adopt if sign test p < 0.05 with at least 10 decided pairs and new faults on at most 2 of 14. The owner's eye decides.
CPU only, no design audit.

## Held-out results, 29 clips
Sync met: LSE-C 4.289 to 4.292, +0.00 (-0.07..0.09). Flicker met: median 1.00, max 1.16. Eye test open: `ai-video-work/review/p30_all_fixes/p30_blind.mp4` (14 pairs, 42 s).
It replaces the P27 and P29 videos for the owner; those two stay unanswered unless we need to know which fix did what.
