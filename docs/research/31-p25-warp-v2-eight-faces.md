# 31 - P25: the warp variants on the 8 new faces (pre-registered 2026-12-22, before running and before any P23 or P24 result)

Setup: same faces, windows and audio as P23, MISMATCHED condition only (own voice, wrong window): 40 windows. Arms: official, m7, w7, u7 (upper lip held), s7 (upper lip held, constant movement removed). Code `tight_batch_v2.py`.
Rule (fixed now): a variant is "at least as good as w7" if the pooled R(v) - R(w7) has its 95 % lower bound (face-cluster bootstrap) above -0.10, with R(v) = (LSE-C(v) - LSE-C(m7)) / (LSE-C(official) - LSE-C(m7)). The warp family "repeats on new faces" if pooled R >= 0.4 with the lower bound above 0.2. Report per face. The owner's eye decides between variants.

## Result (2026-12-22; 40 mismatched windows, 8 faces)
Recovery: w7 0.33 (0.13-0.50), u7 0.43 (0.26-0.61), s7 0.50 (0.36-0.64). u7 - w7 +0.10 (0.05-0.17), s7 - w7 +0.17 (0.07-0.29). u7 and s7 meet the "repeats on new faces" rule (>= 0.4, lower bound > 0.2); w7 does not (as in P23). Per face s7 ranges 0.17 (es_jesus, mic across mouth) to 1.13 (en_sudha). SyncNet only; the owner's eye decides.
