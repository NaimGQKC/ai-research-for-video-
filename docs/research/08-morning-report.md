# Morning report (2026-12-16, written overnight)

Short version. Details and every number: `07-overnight-results.md` and `results/ledger.csv` (one row per run).

## What to do first (5 minutes)
Open the 4 videos in `review/` (`compare_s02_en.mp4`, `compare_s03_en.mp4`, `compare_s06_es.mp4`, `compare_s08_es.mp4`).
Each shows 3 versions side by side with the same voice: **A** MuseTalk (the old one), **B** LatentSync 1.5 with the cheap settings found tonight, **C** LatentSync 1.6 (bigger mouth image, slower).
Tell me: is B or C above 5/10 on the lips? Which one is best? Are the lips still "hovering"? My numbers are only stand-ins for your eye, and this is the one thing I cannot measure.
(The videos use the stock test face. Test only, never show to clients.)

## What I found (all measured on this laptop, 10 sentences, English + Spanish)
1. **The cheap setup is as good as the expensive one.** LatentSync with 5 steps instead of 20, 8-bit weights, and a smarter paste-back keeps the same lip-sync and lip-closing scores. About 4x fewer refinement passes (an earlier "7x" mixed in a lower-quality setting). Memory use drops from 6-7 GB to 2-3 GB.
2. **The "soft face" was partly our own pipeline.** The stock code pastes a low-resolution copy of the whole face back and saves with a weak encoder. Pasting back only the mouth area and encoding properly brings eye sharpness from 47% to 87% of the real video. No model change needed.
3. **Stronger "guidance" (how hard the model follows the audio) helps the lips.** Setting 2.0 beats the default 1.5 on both sync and lip-closing, in both languages. At 3.0 lips close even more but sync gets worse, so it is probably over-doing it. Needs your eye.
4. **Both small models (MuseTalk, LatentSync) are still clearly softer at the mouth than a real video** (mouth sharpness about 0.2 of real). That is the remaining gap, and 1.6 (bigger mouth image) only moves it from 0.23 to 0.25 while being 2.3x slower. Not worth it yet.
5. **"Hovering" is not jitter.** The mouth does not shake more than a real speaker's. What differs: MuseTalk's mouth is narrower than the real face (pursed), and both models place the mouth slightly closer to the nose. Together with the soft, paler patch around the mouth, that is probably what looks "bizarre". It looks like a rendering/appearance problem, not a timing problem.
6. **Spanish is still weaker than English** on every sync number, for every model.
7. **Things that did NOT help:** generating fewer frames per chunk (hurts sync), half the frame rate (fine in English, hurts Spanish sync), 2 steps instead of 5 (loses sync), predicting mouth opening from the audio alone with the little data I have (too weak to use).

## Can it run on a phone / weak laptop?
- Memory: yes, about 2-3 GB with 8-bit weights.
- Speed: no, not yet. On the CPU alone (this laptop's 8 cores, probably 2-3x faster than a corporate laptop) one 3-second clip needs about 13 minutes at 5 steps (1.6: about an hour). I did not test a phone (no phone available).
- What would change that by 10-50x: a model that makes the mouth in 1-2 steps instead of 5. Recent papers claim exactly that (FlashLips, Lip Forcing, TempoSyncDiff; links in the results file), but I found no downloadable weights for them. Their claims are unverified.

## Decisions for you
1. After watching the videos: is quality good enough in B, or is the soft mouth still the blocker?
2. Next research step (my suggestion, in order): (a) train or fine-tune a small few-step mouth model on this laptop (the "make it 10-50x cheaper" route; real work, uncertain on 8 GB), (b) keep checking whether FlashLips-style weights get released, (c) polish the cheap pipeline (sharpening the mouth patch, colour match).
3. The 5 volunteers with the blind rating sheet are still the proper test (`ai-video-work\blind_mt15\sheet`).

## Housekeeping
- Everything is committed locally. Nothing was pushed (the GitHub sign-in popup problem). Say the word when you want to try pushing.
- Disk: about 250 GB free. LatentSync 1.6 lives in its own folder/environment (`LatentSync16`, `latentsync16`); the working 1.5 setup is untouched.
