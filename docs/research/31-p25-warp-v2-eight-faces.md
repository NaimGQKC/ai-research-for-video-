# 31 - P25: the warp variants on the 8 new faces (pre-registered 2026-12-22, before running and before any P23 or P24 result)

Setup: same faces, windows and audio as P23, MISMATCHED condition only (own voice, wrong window): 40 windows. Arms: official, m7, w7, u7 (upper lip held), s7 (upper lip held, constant movement removed). Code `tight_batch_v2.py`.
Rule (fixed now): a variant is "at least as good as w7" if the pooled R(v) - R(w7) has its 95 % lower bound (face-cluster bootstrap) above -0.10, with R(v) = (LSE-C(v) - LSE-C(m7)) / (LSE-C(official) - LSE-C(m7)). The warp family "repeats on new faces" if pooled R >= 0.4 with the lower bound above 0.2. Report per face. The owner's eye decides between variants.
