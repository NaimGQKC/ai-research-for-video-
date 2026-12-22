# 39 - P31: does the slower model look better, now that time does not matter? (2026-12-22)

LatentSync 1.6 (512-px face, 20 passes, guidance 2.0, seed 1247) against our current best (MuseTalk 1.5 + package of doc 38).
First look on 5 tuning clips, one per face: enph05hb, en_omar_3, en_kendra_1, en_william_1, en_sudha_2. No claim comes from this look.
It only decides whether a held-out test with rules is worth it: go on if, by my eye, teeth and lips look better than ours on at least 3 of 5 faces and worse on none.
Earlier finding (doc 07): at 5 passes 1.6 was hardly sharper than 1.5 and the owner disliked the teeth.

Note: the first 10 runs failed at the paste step, because our mask-only paste was written for the 1.5 code (numpy) and 1.6 passes tensors. Fixed in
`harness/eval/profile_latentsync.py`; the raw faces are now saved too (`runs/<name>/raw.npz`), so new pasting can be tried without generating again.
