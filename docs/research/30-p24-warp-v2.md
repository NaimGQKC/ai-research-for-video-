# 30 - P24: two fixes to the jaw warp (pre-registered 2026-12-22, before running)

Why (audit I3): the warp also drags the upper lip and mouth corners (an extra line above the lip in one frame), and much of the movement is a constant offset not related to the words. Code: `harness/product/tight_batch_v2.py` (the running P23 keeps the old code).
Arms on the presenter, same 24 sentences and window as P22: official, m7, w7 (old warp), u7 (upper lip and corners held still), s7 (u7 plus the constant part of the movement removed).
Pass rule (fixed now): a variant replaces w7 if its recovery R = (LSE-C(v) - LSE-C(m7)) / (LSE-C(official) - LSE-C(m7)) is not lower than w7's by more than 0.05 (paired bootstrap over sentences, lower bound of R(v) - R(w7) above -0.10), AND the owner prefers it or sees no difference in a blind comparison. SyncNet alone does not choose. Headset-mic movement is not addressed here.

## Result (2026-12-22; 24 sentences, one presenter)
Recovery: w7 0.51 (0.40-0.62), u7 0.50 (0.40-0.61), s7 0.52 (0.42-0.63). u7 - w7 = -0.007 (-0.07..0.05), s7 - w7 = +0.015 (-0.04..0.07). Both fixes are "at least as good" on sync by the pre-set rule; neither changes the score. Choice is by the owner's eye (blind video to be sent).
