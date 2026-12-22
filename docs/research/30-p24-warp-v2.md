# 30 - P24: two fixes to the jaw warp (pre-registered 2026-12-22, before running)

Why (audit I3): the warp also drags the upper lip and mouth corners (an extra line above the lip in one frame), and much of the movement is a constant offset not related to the words. Code: `harness/product/tight_batch_v2.py` (the running P23 keeps the old code).
Arms on the presenter, same 24 sentences and window as P22: official, m7, w7 (old warp), u7 (upper lip and corners held still), s7 (u7 plus the constant part of the movement removed).
Pass rule (fixed now): a variant replaces w7 if its recovery R = (LSE-C(v) - LSE-C(m7)) / (LSE-C(official) - LSE-C(m7)) is not lower than w7's by more than 0.05 (paired bootstrap over sentences, lower bound of R(v) - R(w7) above -0.10), AND the owner prefers it or sees no difference in a blind comparison. SyncNet alone does not choose. Headset-mic movement is not addressed here.
