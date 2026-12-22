# 39 - P31: does the slower model look better, now that time does not matter? (2026-12-22)

LatentSync 1.6 (512-px face, 20 passes, guidance 2.0, seed 1247) against our current best (MuseTalk 1.5 + package of doc 38).
First look on 5 tuning clips, one per face: enph05hb, en_omar_3, en_kendra_1, en_william_1, en_sudha_2. No claim comes from this look.
It only decides whether a held-out test with rules is worth it: go on if, by my eye, teeth and lips look better than ours on at least 3 of 5 faces and worse on none.
Earlier finding (doc 07): at 5 passes 1.6 was hardly sharper than 1.5 and the owner disliked the teeth.

Note: the first 10 runs failed at the paste step, because our mask-only paste was written for the 1.5 code (numpy) and 1.6 passes tensors. Fixed in
`harness/eval/profile_latentsync.py`; the raw faces are now saved too (`runs/<name>/raw.npz`), so new pasting can be tried without generating again.

## First look, 20 passes, 5 tuning clips (about 5 minutes per 3 s clip, 4.3 GB)
- By my eye on 4 stills per clip: lip colour, lip texture and teeth are much closer to the person on en_william, en_kendra and most of en_omar; en_omar has ghost lips in two of
  four stills, en_sudha has a slab of teeth. So the "worse on none" rule is NOT met as it stands.
- Sync LSE-C (`results/round3/p31_look_sync.csv`): LatentSync 6.12, ours 4.43, untouched footage with the new sound 1.77; LatentSync above ours on 5 of 5.
  Caution: LatentSync was trained with a SyncNet loss, so this score favours it. n = 5, tuning clips.
- Guess for the ghosts: the model sees the original frame, old mouth included, as its reference. Test `ref`: the reference is the nearest frame with a nearly closed mouth
  (lowest 20 % of lip gap). Same seed, everything else equal. Keep it if ghosts go on en_omar and sync does not drop by more than 0.3 on average.

## Closed-mouth reference, 2 clips
Sync up on both: en_omar_3 4.30 to 4.80, en_sudha_2 4.91 to 5.64. In the stills, the standard run copies the old mouth in some frames (en_omar f50, f60; en_sudha f50) and the
closed reference does not. But the ghost lips on en_omar (f24, faint at f40) are still there, so the guess about their cause was wrong and the "ghosts gone" rule is not met.
Next: en_omar_3, first 48 frames, closed reference, one change at a time: guidance 1.5, guidance 1.0, another seed (2). Question: does the ghost at f24 go?

## Ghost lips: cause found (en_omar_3, 48 frames, 8 stills per arm)
Another seed at guidance 2.0: ghost still there (f22, f24). Guidance 1.5: nearly gone (faint light edge at f24). Guidance 1.0: gone, but the mouth shapes differ less between frames.
So the ghost comes from the guidance strength, not from the seed or the reference. (One clip, by my eye.)

## Next, rule written before the run
`ref15` = closed-mouth reference + guidance 1.5, all 5 tuning clips. Candidate for the held-out test if mean LSE-C is at least 5.5 (ours 4.43, first LatentSync run 6.12)
and I see no ghost lips in 8 stills per clip.

## Result of `ref15`, 5 tuning clips
LSE-C 6.30 (first LatentSync run 6.12, ours 4.43), above ours on 5 of 5. No ghost lips in 8 stills per clip. Both parts of the rule met: it goes to a held-out test (doc 40).
Seen in the stills: teeth on en_sudha still a bit slab-like; en_william opens the mouth very little. About 5 minutes per 3 s clip.

## Copying check on the same 5 clips (`harness/eval/silent_leak.py`, best lag within 3 frames)
Mean similarity of the mouth opening to the ORIGINAL footage: ours 0.30, first LatentSync run 0.48, `ref15` 0.39. en_sudha stays high in both LatentSync runs (0.75, 0.77).
Widest opening (90th percentile, share of mouth width): ours 0.17, first run 0.20, `ref15` 0.135. So `ref15` opens the mouth less than ours: it may look calmer, or look like mumbling.
Five clips, descriptive only. (`ref15` still had the last-chunk reference fault in these runs.)
