# 27 - P22: is the scorer fooled by ANY jaw motion? Controls for the jaw warp (pre-registered 2026-12-21, before running and before seeing P21)

Why: P21 moves the real jaw to follow the generated one. If SyncNet rewards any loosely speech-like jaw motion, a high P21 score would mean nothing.
Setup: same 24 sentences / window as P19 and P21; arms official, m7, w7 (matched warp), x7 (WRONG timing: the jaw of the time-reversed frame, mouth unchanged), e7 (no generator: jaw moved by audio loudness only, mouth unchanged). Warp code identical across w7/x7/e7; only the jaw target differs.
Recovery R(a) = (LSE-C(a) - LSE-C(m7)) / (LSE-C(official) - LSE-C(m7)), bootstrap over sentences.
Pass rules (fixed now):
1. The warp is REAL (timing matters) if R(w7) - R(x7) >= 0.3 with the 95 % interval above 0.
2. Loudness baseline: if R(e7) >= 0.8 x R(w7), a trivial loudness rule does the job as well as the generated landmarks (then SyncNet is mostly reading a loudness-to-jaw link; report as a metric weakness, and the cheap rule becomes the candidate to eye-test).
3. If R(x7) >= 0.5, any jaw motion games the score: then NO claim of sync improvement from any warp may be made from SyncNet; only the owner's eye counts.
Limits: one face; time reversal keeps amplitude statistics but not smoothness exactly; SyncNet proxy.

**Amendment made before P22 ran (after red-team H2 and code review H1):** (1) the "wrong timing" arm now applies the SAME displacement sequence as the warp, shifted by half the clip, so its size is identical and only the timing is wrong (time reversal was nearly correct mid-clip); (2) the loudness jaw now has the same mean and spread as the generated jaw of the same clip; (3) warp smoothing is a centred 3-frame filter (no lag) instead of the 0.5/0.5 running average that P21 used, so P22's w7 is not identical to P21's w7. Rules unchanged. Report also LSE-D (best-match term) and the plateau (LSE-D + LSE-C) for each arm, and the mean jaw displacement applied per arm.

**Second amendment, still before P22 generated (code audit H4):** P21's warp was mostly detector error (landmarks on a bare crop differ from landmarks on the full frame by up to 29 px at the jaw), so **P21's w7 score is invalid as a test of jaw following** (its official, m7, j7 arms stand). Fixes: generated landmarks are compared with landmarks of the REAL crop taken identically; no edge feathering where the frame clips the region; flow limited to the face; vertical movement only; the mouth mask follows the moved lip outline; x7 = the warp's movements shifted half a clip; e7 = loudness timing with the same per-point mean and spread as the warp. Applied displacements are saved to `disp.csv`. Rules unchanged.
