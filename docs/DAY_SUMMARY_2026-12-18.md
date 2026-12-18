# Summary of 2026-12-18

**Start of day:** MuseTalk (the free model) gave good-enough-for-TikTok mouths but with a diffused, waxy lower face. We had a fine-tuning dead end, a pile of unreliable scores, and the idea of borrowing real mouths from the person's own footage.
**End of day:** a cheap recipe that clearly passes the owner's eye on a hard face: **keep MuseTalk's own mouth, but confine it to a small mouth area and keep everything else from the real frame.** No training, no mouth library, about 7 % more time than MuseTalk's own paste-back.

## Day in order
1. Script-difficulty test (P1, 212 clips): hard scripts give only 0.04-0.06 more failed lip closures per second on this presenter; no useful effect. Lips already close about as often as real speakers here.
2. Timing offset (P2 step 1): SyncNet finds a constant +1 frame (40 ms) on this presenter's clips; opposite sign on the earlier stock face, so it is not a fixed model lag. Not tested by eye.
3. Borrowed real mouths (P5-P7): added real detail fails (doubling, twitching); replacing the mouth is crisper but twitches, halos, odd teeth. Longer context (P7c) made following worse. Tight union mask, rotation, colour pull (P7d) better.
4. **The owner's insight in P7d:** in 2 of 3 pairs the borrowed-mouth version looked the same as MuseTalk's own mouth pasted tightly. So the gain came from the tight paste.
5. **P8 control:** MuseTalk's own mouth only. Tight paste clearly beats MuseTalk's usual lower-face paste; mild sharpening on top: no clear difference.
6. **Full size (P9):** 10 s at 1080p takes 240 s on this laptop (224 s for MuseTalk's own paste), 7.4 GB peak. The model itself is 17 s. The rest is unoptimised work.
7. Novelty check: tight paste is a known pattern; do not claim a new method.

## Numbers worth quoting (all one face, one rater, one run unless stated)
- Real-mouth retrieval: 92.6 % fewer mouth switches with sequence-aware choice (P6) but failed by eye.
- Jerk metric validated against the owner's eye (twitchy version 1.14 vs real; smoother 0.90).
- Wrong-audio leak check: 0.10 (r3), 0.17 (r5, fails the 0.15 rule).
- Timing: 17 s core / 240 s total per 10 s clip; projected 45-55 s per script with caching.

## Honest limits
One presenter (hard face), one rater, crop-level pairs plus one full-size clip, one run. Chin shape is unchanged by tight masks (not measured). Not yet: other faces, Spanish by eye, teeth over long clips, speed work.

## Tomorrow
1. Blind verdict on `review\full10_pair.mp4` (key: KEY_full10_private.csv).
2. Optimisation phase: cache landmarks and face latents per person, paste on face region only, GPU video encode, then measure per-script time.
3. More faces (at least 4) and Spanish, teeth and chin checks.
4. Independent result audit before any public claim; proper literature search before any novelty claim.

Where everything is: `docs/RESEARCH_REPORT.md` (master), `docs/JOURNAL.md` (story), `docs/research/13-novelty-check.md`, `docs/research/14-timing-10s.md`, `results/round3/`, clips in `C:\Users\anaim\ai-video-work\review\`.
