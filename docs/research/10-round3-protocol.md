# Round 3 protocol, version 2 (2026-12-18; v1 audited by an independent reviewer, then rewritten BEFORE any run)

Base model: **untrained MuseTalk 1.5** (owner's blind pick in round 2). Core problem: **mouth quality**, not timing.
Round-2 physio clips and offset clips are **not valid evidence** (looped 6 s face, tiny counts) and are not reused.
Changes from v1 after the audit: new closure metric (fixed per-face denominator, isolated sounds only, failures per second), voice crossed with difficulty, matched speech rate, outcome "inconclusive" defined, owner tests re-sized, P3b blend defined and sharpness validated by eye first, P4 deferred and redesigned, P3a made descriptive.

## Closure metric v2 (used by P1; replaces `closure_depth`)
- Events are lip-closing **sounds**, approximated by letter rules: English p, b, m (not "ph", not silent b in "mb" word endings or "bt"); Spanish p, m, and b/v only when word-initial after a pause or after m/n (the other b/v are soft and do not close the lips).
- An event counts only if it is **isolated**: no other event within 0.25 s (so closed-mouth runs and neighbours do not leak into each other).
- Per event: the smallest lip gap (inner-lip gap / mouth width) within +-0.08 s of the letter's centre.
- **Fixed denominator** D per language and face: the median lip gap over speech frames pooled over **all clips in the experiment, both arms** (so hard sentences cannot lower their own denominator). Normalised depth = min gap / D.
- **Failure threshold T_fail** fixed from outside data: the 90th percentile of normalised depth over isolated events of the 7 real speakers (real transcripts, same rules), computed before any generated clip is scored. A generated event with depth above T_fail is a "failed closure".
- Outcomes: (A) mean normalised depth per event; (B) **failed closures per second of speech** (the product-relevant number). Numbers in scripts are written as words (digits break the aligner). Spanish and English are analysed separately.

## P1. Script lever (does wording change visible mouth failures?)
Question: same model, face, voices; do sentences built from few lip-closing sounds show fewer failed closures per second than sentences with many?
- Sentences: phrase banks (real estate and physio, English and Spanish) combined into natural two-sentence scripts; "easy" = at most 1 isolated event, "hard" = at least 4, by the rules above, fixed before any video. Easy and hard are **paired and matched** on audio duration (+-10%) and word count; no clause used more than 4 times (relaxed from 3 and from +-10% duration / 2 words to 4 / +-12% / 3 words, decided before any video, because the stricter rules gave only 9-11 pairs per language-domain). 15 pairs per language-domain => **30 easy and 30 hard per language** (60 sentences each language, 120 total).
- **Voice crossed with difficulty:** every sentence is rendered with both voices of its language (two per language) => **240 clips**. Audio 3.2-5.5 s; stock 6 s face used once, **never looped**. Speech rate (letters per second) is reported per cell and must match within 10%, else the pairing is redone.
- Analysis: per-language contrast hard minus easy, **cluster bootstrap over sentences** (voice is nested inside sentence). Because sentences come from shared clause banks, any claim is limited to "this bank of phrases".
- Outcome B pass rule (per language): hard minus easy failed closures per second >= 0.5 with the 95% range above 0.2 => **script lever worth using**. Range includes 0.2 and 0.9 or more (cannot tell) => **inconclusive**. Whole range below 0.2 => **no useful effect**. Outcome A is reported but is not the decision.
- This tests the **product lever** (fewer visible failures per clip), not whether the model is "worse at hard sounds" per event; per-event depth (A) is reported separately for that.
- Eye check: owner blind-picks the better mouth in 12 hard/easy pairs (6 per language, a pair differing only in difficulty): if the owner cannot tell easy from hard in at least 4 of the 6 in a language, the score gain is called "not visible". (Owner time: about 10 minutes.)
- Smoke test: 4 clips and a look at 10 frames per cell before the full run.
- Limit: closure depth separates real from generated speech (real 0.14-0.45, MuseTalk about 0.75 in the old metric) but a real-speech easy/hard control does not exist; coarticulation alone could change depth, so outcome A is descriptive.

## P2. Timing shift
- Step 1: from all P1 clips measure SyncNet's detected offset (whole 40 ms frames). Constant offset = median not 0 and 95% range (cluster bootstrap) excludes 0.
- Step 2 (only if step 1 finds an offset): 12 new clips, each in three versions: audio shifted by -c, 0, +c (c = the found offset). Owner **3-way blind pick of the most in-sync version, 12 trials**. Pass: the corrected version is picked in at least 7 of 12 (chance one third, probability of 7 or more by luck about 3%). No confidence criterion (SyncNet confidence barely changes with a pure shift). One frame (40 ms) is near what people notice, so a one-frame offset is expected to be hard to see: that is itself a possible result.

## P3. Face and mouth size, and damping (owner's idea)
3a. **Descriptive only (n = 9 faces, no pass rule).** Same 20 sentences on 9 faces (stock face, main person, 7 real speakers). Per face: sharpness vs that face's own source frames, failed closures per second, mouth width / face width, mouth opening range, face height in pixels at the 256 crop. Report all 9 as a table; correlation shown, not tested. The faces differ in resolution, pose and lighting, so mouth size is confounded: any pattern is a hypothesis for a later controlled test.
3b. **Mouth damping, defined:** `out = silent_out + alpha * (out - silent_out)` on the **UNet output latent before decoding**, silent_out = same frame with silent audio. alpha in {0.7, 0.85, 1.0}. (alpha above 1 dropped: extrapolation artefacts.) Expected side effect: smaller mouth motion; a cross-fade can blur.
- **Metric validation first:** the owner picks the sharper mouth in 4 blind clip pairs (alpha 0.7 vs 1.0, from round-2-style clips) ; the sharpness metric is trusted only if it agrees in at least 3 of 4. Round 2 showed it can disagree with the eye (paired test vs dubbing).
- Decision is the owner's blind pick: 8 pairs (alpha 0.85 or 0.7 vs 1.0); the damped version must be preferred in at least 7 of 8 (chance 3.5%) **and** failed closures per second must not rise. Exploratory until repeated on a second face.

## P4. Audio-only mouth opening for a new person (deferred, lowest priority)
Needs a new data pipeline (8 people) and `audio_only.py` is hard-coded to one recording. Redesign when reached: leave-one-speaker-out; validation taken from other speakers, not the held-out one; per-person untrained-MuseTalk baseline on the same frames; shuffled-audio control; 3 seeds; pass = beats that person's MuseTalk baseline for at least 6 of 8 people. The earlier cross-speaker test (0.16-0.23) makes failure likely; no GPU time until P1-P3 are done.

## Logging, order, audit
Every run is added to `results/ledger.csv` and its settings saved in `results/round3/`. Order: smoke test, P1, P2 step 1, P3b/3a, owner's eye checks bundled into one sheet. A reviewer audits the results (rules 1-16) before I report. All claims are limited to the **stock face** and **MuseTalk 1.5** unless more faces are tested.

## P5. Real-mouth detail transfer (the "bigger fish" candidate; from the scout report, idea 1; moved to run FIRST)
Why: round-2 "ceiling" = a real frame through the image compressor (VAE) alone: mouth sharpness 0.77 of real. The models give 0.31-0.37. So most of the lost sharpness happens inside the model, not in the compressor. Idea (ours, training-free, inspired by RGOR arXiv 2609.38019, which we cannot copy: it trains on 4 big GPUs): for each generated frame, take the real frame from the same person's training footage whose mouth is closest in opening and width (landmarks), align its mouth crop to the generated mouth, take only its fine-detail band (image minus a blurred copy) and add it inside the mouth mask at strength s in {0.5, 1.0}.
- Data: the main person; retrieval pool = his training footage only (never the held-out speech). Test: the 750 held-out frames of the paired test (known real mouth) in 15 s blocks, plus the dubbing pairings (English and Spanish speech) for the eye.
- Metrics: mouth sharpness vs real (as in the paired test); "follows real mouth" correlation (must not drop by more than 0.03; transfer must not change what the mouth does); wrong-audio control (still about 0); a **leak check**: correlation between the output's mouth opening and the retrieved frame's opening beyond what the true audio explains must not rise.
- Pass: sharpness at s = 1.0 reaches >= 0.50 (from 0.31) with the other checks held, **and** the owner blind-prefers the transfer in at least 7 of 8 pairs and sees no ghost double lip lines or pasted teeth. Range reported by cluster bootstrap over the 15 s blocks. Anything else: no effect / inconclusive, reported as such.
- Why it might fail: lip edges of the retrieved mouth do not line up (double lines), teeth shape of the real frame contradicts the generated opening, flicker as the retrieved frame jumps (mitigate by smoothing the choice over time).
- Not a general claim: works only for a person we have footage of (fits the product: the client records a few minutes once).
Later queue (not in this round unless P1-P5 finish early): decoder-only fine-tune of the VAE on his mouth crops; lips-weighted loss recipe (FlashLips/VidDub); mouth-only restorer (GFPGAN, Apache-2.0); HighSync model trial. See `10-scout-report.md`; its claims are tagged verified/unverified.
