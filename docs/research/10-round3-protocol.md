# Round 3 protocol (written 2026-12-18, BEFORE running anything; follows docs/RESEARCH_RULES.md)

Base model for all of round 3: **untrained MuseTalk 1.5** (owner's blind pick in round 2). Core problem to attack: **mouth quality** (blur, teeth), not timing.
Existing round-2 physio clips and offset clips are **not valid evidence** (looped footage, 5-20 letters per clip) and are not reused.

## P1. Script lever (does wording change mouth quality?)
Question: with the same model, face and voices, do sentences with few lip-closing letters give a better mouth than sentences with many?
- Sentence bank: built from phrase banks (real-estate and physio, English and Spanish), grammatical and natural. Difficulty = share of lip-closing letters (p, b, m; plus v in Spanish) per 100 letters. Thresholds for "easy" and "hard" are fixed from the pool's distribution **before any video is made**.
- Design: language (2) x domain (2) x difficulty (2) x **30 sentences** = 240 clips. Easy and hard matched on audio length (+-10%) and word count. Audio 3.5-5.5 s so the 6 s stock face is used **without looping**. Two voices per language, alternating.
- Metrics per clip: lip-closure depth over its lip-closing letters; mouth sharpness vs the real stock footage. Pooled per cell, bootstrap 95% range over sentences.
- Pass rule: hard minus easy closure depth >= 0.10, range excludes 0, in both languages and both domains => **script lever is real**. Under 0.05 or range includes 0 => **no effect**. Otherwise **weak**. Sharpness is secondary.
- Eye check: owner blind-picks 10 easy/hard pairs per language (about 10 minutes). If score and eye disagree, that is the result.
- Metric validity: closure depth separates real from generated speech (real 0.14-0.45, MuseTalk about 0.75) but is **unvalidated for easy vs hard within one model**; the eye check is the validation. I also view 10 random frames per cell before scoring.

## P2. Timing shift (does moving the audio help?)
- Step 1: from all P1 clips measure SyncNet's detected offset (frames). Question: is there a constant offset (median not 0, range excludes 0)?
- Step 2: for 24 new non-looped clips build versions with audio shifted by {0, -corr, +corr}, score SyncNet confidence, and the owner blind-picks the most in-sync version for 8 of them.
- Pass: median offset range excludes 0 AND the corrected version is picked by the owner in at least 6 of 8 AND confidence does not fall => apply the shift as a standard post step. Otherwise no effect.
- Note (not proof): an earlier one-clip test found about 80 ms off; that is a hint, not evidence.

## P3. Does the face matter, and does damping the mouth help? (owner's idea)
3a. Face choice. Same 20 audio sentences (10 EN, 10 ES from P1) on **9 faces**: the stock face, the main person, and the 7 real speakers. Outcome per face: mouth sharpness vs that face's own real clip, closure depth, plus the face's mouth size (inner-lip width / face width) and mouth-opening range. Rank correlation across the 9 faces. Only 9 faces exist, so any result is marked **weak/exploratory**; I will source more faces if it looks promising.
3b. Mouth damping (audio-guidance scale). Output = silent-audio output + alpha x (output - silent-audio output), alpha in {0.6, 0.8, 1.0, 1.3}, on 30 P1 clips. Metrics: mouth sharpness, closure depth, SyncNet confidence, owner blind pick on 8 clips per alpha pair. Pass: some alpha raises sharpness by >= 0.05 (absolute, vs alpha 1.0) with confidence loss under 10% and the owner not preferring alpha 1.0. Exploratory until repeated on a second face.

## P4. Audio-only mouth opening: does it work for a new person?
Question: trained on other people, can it predict a new person's mouth opening from sound alone? Data: the main person (13 min) and the 7 real speakers (raw footage 44-211 s each). Mouth opening normalised per person. Leave-one-speaker-out. Pass: held-out correlation >= 0.6 on at least 6 of 8 people (untrained MuseTalk is about 0.6 on the main person). If it fails (the earlier cross-speaker test got 0.16-0.23), the idea is parked and only the one-person version remains (per-person, 8 minutes of footage).

## Order and cost
P1 clip generation about 2-3 h GPU (one model load, batched), P2 about 30 min, P3a 30 min, P3b 1 h, P4 about 1 h. Smoke test on 4 clips before each long run. Temperature guard on. Design audit by a separate reviewer before the first run; result audit after.

## What each outcome means
- P1 real, P3b or P3a positive: the cheap levers (wording, face choice, damping) are our route; no new model needed.
- All negative: the mouth blur is inside the model and needs a new component (restorer or different model); see scout report `10-scout-report.md`.
