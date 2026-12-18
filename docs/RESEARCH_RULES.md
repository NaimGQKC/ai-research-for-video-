# Research rules (agreed 2026-12-18)

Why: the owner must be able to rely on our results. Round 2 had weak tests (12 clips, looped footage, 5-20 letters per clip). These rules stop that. Claude follows them on every experiment and says so when one is broken.

## Before running (write it down first, in the journal)
1. **One question, one change.** Each experiment changes one thing. Name the question in one sentence.
2. **Pass rule written before the run**: exact numbers and the direction that count as "works", "no effect", "worse". "Inconclusive" is an allowed outcome and is never rewritten as a win.
3. **Enough samples.** At least 30 items per condition (sentences, clips or held-out segments), or say up front why fewer is the best we can do and mark the result "weak". Per-item counts too small to measure (for example 5-20 lip-closure letters in a clip) are pooled across items, never read per clip.
4. **Matched conditions.** Same footage, same voice, same length, same crop, same settings in every arm. Only the thing under test differs. No looped or cut footage: if the source is shorter than the audio, shorten the audio or use longer footage.
5. **Controls in every experiment:** the untrained baseline, and a wrong-audio control when a model is trained or tuned (a model that does as well with the wrong audio is cheating).
6. **Repeats.** Anything with randomness (training, sampling) is run at least 3 times with different seeds, or marked "one run".
7. **Use the right test set.** Held-out data that was never trained on or used to pick settings. Settings are chosen on a separate validation split.

## While running
8. **Look at the data first.** Before scoring, view sample frames/clips from each arm and check them (right face, right crop, no black frames, no jumps).
9. **Check the metric before trusting it.** A metric counts only if it agrees with human ratings on our clips (or we say "unvalidated"). SyncNet scores are biased toward models trained on SyncNet. Lip-closure counts are noisy.
10. **Log every run** in `results/ledger.csv` (what, settings, seed, data, date). Save scripts and exact commands in the repo.
11. **Unattended runs:** temperature guard on, `< /dev/null`, Windows-style paths, markers in a log, and a short smoke test on one item before the long run.

## After running
12. **Report the spread,** not just the mean: all per-item numbers, or a bootstrap range. A difference smaller than the spread is "no difference".
13. **The owner's blind eye is final** for anything about how it looks. A score never overrides it; a score and the eye disagreeing is itself a result to record.
14. **Write withdrawn and failed things down** in `docs/JOURNAL.md` the same day, plainly.
15. **Claims need a source.** A number in a report comes from a file in `results/`. A claim about someone else's paper is tagged [verified] (I opened the primary source) or [unverified].
16. **Generalising:** one person's footage proves nothing about other faces. Say "on this face" unless at least 4 different faces (a mix of mouth sizes and both languages) were tested.

## Independent check
17. **Design audit before any new GPU experiment, result audit after.** A separate reviewer (a fresh subagent that did not design or run it) reads the protocol and the raw results against these rules and lists violations. Claude fixes or discloses them before reporting. Audit notes go in the journal.
18. **Idea scouting is separate from testing.** A scout agent proposes ideas from the literature; ideas only become claims after they pass rules 1-16.
