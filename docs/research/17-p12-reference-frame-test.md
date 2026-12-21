# 17 - P12: does the reference frame decide whether the lips close? (pre-registered 2026-12-21, before running)

Why: MuseTalk's input has two parts: the current frame with its lower half masked, and a REFERENCE image. At inference the reference is the SAME frame with its real mouth visible (`vae.get_latents_for_unet`), while in training it is another frame. Hypotheses: the mouth state in the reference biases the generated mouth. Facts that make it worth testing: on the stock face the lips are closed in only ~0.7 % (speech) / ~4-5 % (silence) of frames although the source video has 33 % closed frames; on the Kaufmann driver (P1) isolated B/P/M closures mostly succeed (failed share 5-9 %). Same model, two faces: so something about the face/reference matters. Related literature: FlashLips uses several references and shows they matter (FVD 41 -> 29 for 1 -> 4); HighSync/2511.08613 show crop/reference leakage. Not a new idea to test, but nobody has tested it on MuseTalk's closure that we found.

Setup (no training, no downloads): stock face `v10.mp4` (10 s, never looped; test only, never published), MuseTalk 1.5 fp16 via `harness/eval/bench_ref.py`, official paste-back (as in P1), 53 hard sentences (28 EN, 25 ES; one voice per pair, ids ending in b; 334 s of speech, 532 labelled bilabial events), fixed seed-free (deterministic apart from GPU noise).
Arms: A = reference is the current frame (stock behaviour). B = reference replaced by ONE fixed frame with the most closed mouth in the footage (smallest inner-lip gap / mouth width). C = reference replaced by ONE fixed frame with the most open mouth (control: if reference mouth state matters, C should be worse than A and B better).
Metric: share of isolated B/P/M events whose normalised min lip gap exceeds T_fail (= 0.6106, from `results/round3/t_fail.json`), depth normalised by the pooled median speech gap D per language (`harness/eval/closure_events.py`, `p12_analyze.py`). Paired by sentence; 95 % interval from a bootstrap over sentence pairs (3000 resamples).

Pass rule (fixed now):
1. B reduces the failed share vs A by >= 0.10 absolute, with the 95 % interval above 0, on EN+ES pooled, AND
2. C does not reduce it (C - A >= 0), AND
3. guards: median 90th-percentile mouth opening in B >= 0.8 x A (not frozen), SyncNet LSE-C on 20 random sentences drops by <= 0.5 vs A.
If A's own failed share is below 0.10 there is no room to improve: report "inconclusive, no failure to fix". If B and C both improve, report "any fixed reference helps, mouth-state story not supported".
Owner's blind eye on 4 pairs (A vs B, with and without the pass) comes only if rules 1-3 pass.
Known limits: one face, one footage (10 s), one voice per sentence; the metric is the same one we used for P1 and was only partly validated against real speakers.
