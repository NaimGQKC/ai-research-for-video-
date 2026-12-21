# 26 - P21: jaw-follow warp (pre-registered 2026-12-21, before running)

Why: P19 showed the generated jaw/chin recovers 83% of the sync score the tight paste loses, but pasting it brings back the smooth generated skin (chin detail 0.27 vs 0.99). Idea: keep the REAL pixels and MOVE them so the real chin/jaw follows the generated jaw (smooth thin-plate warp from the jaw landmarks of the generated face, nose used to cancel landmark bias, anchors keep eyes/nose/upper face still, light temporal smoothing), then paste the tight mouth patch on top. CORRECTION (added after agent H1, the experiment unchanged): this is NOT new. Video Rewrite (Bregler, Covell, Slaney 1997, sec. 4.2.3) warps the background face's jaw line to follow the new speech; VDub (2015) moves the jaw keeping the actor's texture in 3D. Safe wording: "revisiting background-jaw warping as a training-free fix for mouth-only pasting with MuseTalk". Also known weakness found by H1: the 0.5/0.5 smoothing in this code delays the warped jaw about one frame (40 ms) behind the mouth.
Checked before running: the warp on one real frame with a synthetic 12-18 px jaw drop looks natural, 0.065 s per frame on CPU.
Setup: same as P19 (presenter, first 3 s window, 24 dubbing sentences); arms official, m7, j7, w7 (= warp + tight mouth). SyncNet on 640-px copies; detail ratios; my own look at 6 frames of 4 sentences; then, only if it passes, a blind eye test for the owner.
Pass rule (fixed now): recovery R(w7) = (LSE-C(w7) - LSE-C(m7)) / (LSE-C(official) - LSE-C(m7)) >= 0.5 with the 95 % interval above 0.3, AND median chin detail of w7 >= 0.75 (m7 = 0.99, usual paste = 0.25), AND no visible warping artefact (bent lines, doubled edges) in the frames I look at.
Limits: one face, one window; landmarks of a generated face can be noisy (jitter risk: check flicker if it passes); SyncNet is a proxy; large head turns untested.

## Result (2026-12-22; 24 sentences, one presenter) - w7 INVALID as a test
Code audit H4 showed this warp was mostly landmark-detector error, so w7 does not test "jaw follows generated jaw". For the record: recovery w7 0.43 (0.31-0.53), chin detail 1.02, numeric rule FAIL; do not cite it for or against the idea. The j7 arm replicates P19 on the same window (recovery 0.82; same data, so not independent).

## How to finish (next session)
P22 (fixed code) runs from the queue, then P14/P15, then P18. Analyse: `p21_p22_analyze.py p22`, `p14_p15_analyze.py` (syncnet env, repo root); P18 needs its analysis written (rule in doc 23).
