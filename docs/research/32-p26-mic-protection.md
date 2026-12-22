# 32 - P26: keep the headset microphone still (pre-registered 2026-12-22, before running and before P25 results)

Why: audits I3/J2: the warp drags headset mics. P23 warp recovery was 0.14 on the Spanish (mic) speakers vs 0.43 on English. Code: `harness/product/tight_batch_v3.py` + `occluder_mask.py` (tuned on these same four clips: not a held-out test of the detector).
Setup: the four mic speakers, the P23 mismatched windows (20), arms official, m7, u7 (upper lip held), p7 (u7 + warp fades out around the mic + mic restored after the paste).
Pass rule (fixed now): p7 replaces u7 for mic wearers if LSE-C(p7) - LSE-C(u7) has its 95 % lower bound (bootstrap over windows) above -0.2, AND the mic visibly stays put in my frame check, AND the owner does not see a ghost, patch or lopsided jaw. Also reported: recovery R(p7) vs R(u7) (the question "was the mic the reason the warp did worse" is answered only if R(p7) - R(u7) >= 0.15 with lower bound above 0; otherwise unanswered).
