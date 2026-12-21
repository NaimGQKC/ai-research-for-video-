# E6 - Independent adversarial audit (2026-12-21)

Scope: RESEARCH_RULES.md vs RESEARCH_REPORT.md (sec 7-9), JOURNAL (end), protocols 10/17/18, results/round3, ledger, metric and paste code. I recomputed numbers read-only on CPU. Nothing was edited, run on GPU or downloaded. Items marked (recomputed) are mine.

## 0. Headline findings (most serious first)
1. **"Two faces" in P12 and P13 are one face.** `v10_stock.mp4` is the first 10 s of `ft/clips/en_driver.mp4` (same room, same frames; ffmpeg PSNR 54 dB over 75 frames; both 1080p/25 fps) (recomputed). P13 per-sentence LSE-C correlates 0.98 across the two "faces" (max abs diff 0.48), mouth detail differs by <=0.007. The P13 rule "on BOTH faces" and the P12 premise ("same model, two faces, so something about the face matters", doc 17) are void. Rule 16 (>=4 faces) is met by zero experiments after round 1.
2. **The headline recipe (tight paste) has a large, replicated sync cost that is absent from the claims table and the deck.** P13 stock-footage, 36 sentences, tight-7 minus official LSE-C = -1.28 (95% -1.43..-1.13), tight lower in 36/36 sentences; m14 -1.04, m24 -0.78 (still > the pre-set 0.5 tolerance); driver arm m7 -1.28 (`p13_sync_*.csv`, recomputed). Same sign as the 5 s / 10 s clips (-1.3 / -1.7). Claim C5 and the deck line ("preferred in my blind side-by-sides") never mention it.
3. **All eye tests behind C3/C5 were done on ORIGINAL speech, not dubbing.** `tight_paste_eval.py` takes held-out crops of the real footage and muxes the real audio (`FULL16K.wav`, `-ss idx[test[s]]`). The real jaw, cheeks and head motion are then in sync with the audio and stay in the frame under a tight mask. In real dubbing (new audio, old footage) that residual motion contradicts the audio. The owner's complaint on the 5.5 s dubbed clip ("audio clearly not following the lips") and the P13 sync drop are exactly what this predicts. Untested; the silent-audio test measures inner-lip gap only, not jaw/chin motion.
4. **Evidence for the "first clear win" is n = 2 pairs.** P8 sent 8 pairs; `p8_for_owner` holds pair01, 02, 05, 06 only (KEY_p8: 01 and 02 = official_like vs tight; 05/06 = tight vs tight_sharp). So "tight clearly beats usual paste" rests on 2 clips + 3 P7d clips, one rater who proposed the idea, no pre-registered pass rule for P8 (no P8 section in doc 10). The "official_like" arm is a re-implementation (lower 50% of a 256 crop, Gaussian sigma 6), not MuseTalk's face-parsing `get_image`.
5. **Failure-share metric is dominated by two unvalidated choices.** T_fail = 0.611 reproduces only with per-speaker D (recomputed; script not in repo); its event-bootstrap CI is 0.46-0.66 and speaker-clustered would be wider. P12 arm A failed share ranges 0.39 (T=0.46) / 0.20 (0.55) / 0.116 (0.611) / 0.078 (0.66) / 0.02 (0.75) (recomputed). With P1's D instead of P12's pooled D, the SAME 53 sentences / voice / footage / model give 6.1% (P1, 18/293) vs 11.6% (P12 A, 34/293). A nominal replicate disagrees by 5.5 points, same size as the B-A effect (+4.7).

## 1. Claims table
| ID | Rating | Reason |
|---|---|---|
| A1 | WEAK | Anecdotes (P6, E4); no count of agreements vs disagreements; the jerk metric "agrees" once. One rater. |
| A2 | SUPPORTED | p5_scores: unsharp2 1.288, random real mouth 0.678 vs base 0.311. Known property of Laplacian variance. |
| A3 | UNSUPPORTED (by own data) | Second-hand; own ledger shows LatentSync LSE-C 6.96 vs MuseTalk 5.16, which cannot separate bias from quality. Keep tagged "not ours". |
| A4 | WEAK | One arm (P7a), one rater; a pooled opening correlation cannot see twitch by construction. |
| B1 | SUPPORTED | Wrong-audio control present. One run, one seed (rule 6: say "one run"). |
| B2 | WEAK / MISLEADING WORDING | E4 differs from E3 in judge AND batch (2 vs 4?) AND steps (6000 vs 4000); causal wording "sync-judge training improves timing" is confounded. "Lower mouth detail" uses the Laplacian metric the report calls gameable. |
| B3 | WEAK | One clip, 4-way pick, chance 25%. |
| B4 | SUPPORTED (caveat) | Laplacian ratio only, one person. |
| B5 | UNSUPPORTED | 0.72 vs 0.63 is in-domain personalised regression vs generic model, 30 s held-out, no CI. The measurement artefact is as large as the effect: base_tight (same mouth, crisper frame) scores 0.730 vs plain 0.650 (+0.08) on the same metric (p7d_scores). |
| C1 | WEAK | Eye, one rater, one face. |
| C2 | WEAK | "92% fewer switches" is a deterministic effect of a chosen switch cost vs a no-continuity greedy strawman; a bootstrap over blocks of an algorithm parameter adds nothing. |
| C3 | MISLEADING WORDING | Crispness came from pasting onto the real frame (report's own caveat; P8 then shows own-mouth tight paste gives the gain). Row still implies the real mouth is the cause. "Plain" = raw 256 crop. |
| C4 | WEAK | 10 of 12 pairs judged (stopping when tired), two variants pooled (sharp, sharp+smooth), owner said "not big enough"; P8 later finds no effect of sharpening. Judgements live only in the journal, not `results/` (rule 15). |
| C5 | UNSUPPORTED as worded | See 0.3, 0.4. Mechanism is partly tautological: keeping more real pixels looks more real. Needed question (does it look right under dubbing, at full size) is unanswered; `full10_pair` verdict pending and has fixed sides (A=official left, tight right). |
| D1 | WEAK | 10 sentences, one face, LSE-C 6.96 -> 6.81 (q8fast), SD across sentences ~0.8, no CI; "same" = "cannot tell". Peak memory 6.5-7.2 GB -> 2.2 GB is real in the ledger (3.0x). Buggy rows remain unflagged (`lsx_base_seqcfg*` LSE-C 0.5, LSE-D 11.7). |
| X1 | MISLEADING WORDING | Rule threshold (hard-easy >= 0.5 failures/s) was unreachable: hard scripts have 1.05 isolated events/s, so even a 48% fail rate is required; real speakers fail 10% by construction. Result actually shows hard scripts fail ~7x more per second (0.051 vs 0.007, CI > 0), just rarely in absolute terms. "Script wording does not matter" is wrong; "rare either way, ~1 per 20 s" is right. Easy arm = 22 (EN) and 30 (ES) events, 2 and 3 failures (recomputed). |
| X2 | UNSUPPORTED | Compares two metric versions on two footages; the P12 "stock" is not a second face. |
Missing from table: P2 constant +1 frame (SUPPORTED as a SyncNet reading, 119/120, but cluster CI [1,1] is degenerate; real-speaker LSE-C in own CSV is 4.1-6.9, not "7-9" as the journal says); P12 negative result (WEAK, see 0.5); the P13/P10 sync cost (add it).

## 2. Statistical validity
- **Independence.** P1/P5-P8/P12/P13 use ONE person, the first 2.5-7 s of the same footage for every clip. Sentences are built from shared clause banks; frames within a block are autocorrelated (750 frames = 30 s of one speaker). Effective n is clips x faces = clips x 1.
- **P13 bootstrap** is a sentence-level percentile bootstrap; fine for a paired difference, but pooling "two faces" doubles nothing.
- **Eye studies:** n = 2 (P8 headline), 3 (P7d), 4-12 (others); one rater who designed the arms and knows the hypotheses; arms are identifiable by skin texture alone, so blinding is nominal. No chance baseline or sign test reported.
- **Multiple comparisons / forking paths:** P5 -> P6 -> P7a -> P7b -> P7c -> P7d -> P8 each redesigned after the owner's reaction; jerk metric invented after P7a and "validated" on that single observation; P7d failed its pre-set wrong-audio rule (0.174 > 0.15) and clips were still sent. No correction, no list of looks.
- **Pre-registration:** P12 doc mtime 15:49 precedes generation (15:53) but was first committed at 18:09 together with the result (git f076dc1): the commit history does not prove it. P13 doc was committed 18:14:15; generation log starts 18:13. The working-copy P13 doc changed after commit (five pastes/5 arms/360 clips -> four/4/288), mtime 19:05, after generation, before scoring: harmless clean-up, but uncommitted. P12's first scoring run failed (`score a/b/c rc=1`) and was rerun without a note. `p13_analyze.py` (written 19:16) operationalises "cheek/chin detail" as chin only; cheek is 1.00 by construction.
- **Rule 10/17:** P1-P13 runs are not in `results/ledger.csv` (only P9 rows). No audit note exists in the journal after the protocol-v2 audit.
- **Reproducibility:** p1/p12 analysis read `C:/.../p1/audio/pairs.tsv`; p13 reads `p13/*/details.csv`; the script producing `t_fail.json` is not in the repo.

## 3. Metric validity
- **D from CTC spikes.** `closure_metric.letter_times` builds the "speech" mask from letter spans (1-2 emission frames). P1 uses 34.8 of 155.9 frames per clip (22%); real speaker en_sam: 92 speech frames in a 19 s speech (recomputed). D is the median over letter-peak frames, undocumented.
- **D mismatch:** T_fail uses per-speaker D; generated clips use D pooled over all clips of a language, and in P12 pooled over arms (arm B's speech gap is 11% larger, 0.081 vs 0.073). Real-speaker D ranges 0.017-0.211; generated 0.073-0.096.
- **Loose vs strict closure contradict each other.** In P12 arm A, 91% of isolated events have min gap < CLOSE_T (0.05) and 36% < 0.03 (recomputed). The 5.5 s clip reports 0.7% closed frames (<0.05). The report keeps both stories ("closes fine" and "never closes"). The min over +-2 frames of a landmark track also favours jittery mouths.
- **MediaPipe on generated mouths:** no landmark-error study; tracking mode (`static_image_mode=False`) may smooth. Landmark-based metrics depend on frame type: base_tight vs plain +0.08 mouth_corr for an identical mouth; tight p90 opening 0.232 vs source 0.222 and official 0.203 (p10). Do not compare arms across paste methods on landmark metrics.
- **SyncNet:** 640-px re-encoded (crf 14) 3-s clips, one rater-free metric but not shift-invariant (lit A). Real speakers score 4.1-6.9 (`real_speakers_syncnet.csv`), so absolute thresholds are meaningless; only paired differences count. P13 offsets are 1 (or 2 on 4-5 tight clips), consistent with residual real-motion.
- **Laplacian variance:** rejected by the report; yet B2, B4, D1 and P13's detail rule still use it. The P13 rule (b) is satisfied by geometry (pixels outside the mask are the source) and tests nothing.
- **Contour jerk / flicker:** flicker < 1 also means "frozen"; plain MuseTalk 0.69 vs tight 0.95 in P8 (tight flickers more); jerk metric validated on n = 1.

## 4. Design confounds
- **P8/P7:** original-speech setting (0.3); "plain" arm = raw 256 crop; owner-proposed hypothesis; 256 -> 512 cubic upscaled crops, not full-size video.
- **P12:** B reference is a single frame (34, gap 0.0, likely a landmark artefact) from a different pose than the current frame; reference swap confounds mouth state with pose, as the doc admits. Raw min-gap medians are identical across arms (0.0337 / 0.0342 / 0.0344); failures come from threshold crossing near T*D = 0.046. No B/C sync guard run (rule 1 failed).
- **P13:** generated mouths identical across arms (good), but differences between arms also change residual real-mouth/jaw pixels, so margin trades "less real motion" against "more generated skin": mechanism not identified. "Margin 7/14/24" is a square dilation kernel of that size (`grow = int(margin*s)|1` with `np.ones((grow, grow))`), i.e. about 3.5/7/12 px radius. All clips share the same 75 source frames. 3-s cut mid-word gives noisy LSE-C.
- **Encode:** `tight_fast`/`tight_inference` mux with default re-encode (crf 18 then x264 default) and no `-shortest`; P13 uses a single crf 14 at 640 px. Timings and visual detail are not comparable across scripts. GPU nondeterminism measured only as 46-49 dB PSNR on one clip; GPU clock 300-645 MHz logged (throttled) so wall times are noisy.

## 5. Overclaiming in text the owner may reuse
- Deck: "Cut a video-dubbing model's GPU memory ~3x (6.7 -> 2.2 GB), same sync scores. Then a simple fix, no training, for its blurry, smoothed-over faces: preferred in my blind side-by-sides." Problems: (a) the memory result is LatentSync 1.5, the fix is MuseTalk; "its" fuses them. (b) "same sync scores" = 10 sentences, one face, no CI, no eye. (c) "preferred in blind side-by-sides" = 2 crop-level pairs on original speech (+3 P7d), the tight paste lowers SyncNet by 1.3 and the owner flagged non-following audio on the full-size dubbed clip. (d) the 3x figure is allocator peak and ingredients (seq-CFG, VAE slicing, int8) are generic.
- "Dozens of controlled tests": numerically-scored experiments with >=30 units are about 8 (P1, P2s1, P5, P6, P7b-d, P12, P13), all one face; eye studies have n=2-12 and one rater. Say "a series of single-face experiments".
- Public `docs/website/research-report.md` still states "lips closed far less than the real speaker" and the 0.75 vs 0.45 closure table from the withdrawn metric, and describes round 2 as pending.
- Section 1 of the report says real-mouth replacement is the lead; sec 7/8 say it is not needed. Update.
- "Novelty": report is careful; keep "no new method".

## 6. Bugs and silent errors
- Latents skip frames with no face (`if bb == coord_placeholder: continue`) while coords/frames keep them: index shift, no assert (tight_inference, tight_fast, tight_batch; also upstream MuseTalk). No count of dropped frames logged.
- `tight_fast`/`tight_inference` ping-pong (`frames + frames[::-1]`) when audio is longer than video; silent violation of rule 4. `bench_ref.py` skips instead (good).
- `score_sync.py`: failure -> empty strings; `p13_analyze` drops such sentences silently; `p1_analyze` drops clips with `face_found` 0 silently; `closure_events.py` records FAILED rows and continues. Report drop counts.
- `closure_events.py`: n_events counts events incl. those without face frames; fine, but `isolated` for doubled letters (pp, mm, bb) silently removes them.
- `silent_leak.py`: `np.roll` wraps; max over 7 lags inflates the correlation (conservative here); `split("/")` breaks on Windows paths.
- `p13_analyze.py`: crashes or returns empty for the driver face until m14/m24 sync CSVs exist (currently absent).
- os.system with unquoted paths in mux step; `T["total"]` includes cache-load; timings single-run.
- Ledger keeps `lsx_base_seqcfg*` rows with broken sync (LSE-C ~0.5) unflagged.

## 7. What an external reviewer asks first
1. Is the sync penalty real and is the tight paste better under actual dubbing? 2. How many faces/raters? 3. Where is the human validation of the closure metric and of MediaPipe on generated mouths? 4. Why not FID/LPIPS/identity against ground truth in the paired setting? 5. Baselines: LatentSync/other open models under the same paste; official `get_image` at full size. 6. Code, clips, licences (CC BY-SA footage, MuseTalk terms). 7. Variance: repeated runs, GPU noise floor.

## 8. Ten most valuable fixes, by value / cost
1. **Correct the claims now** (C3, C5, D1, X1, X2, B5, add sync cost, "stock = same footage", deck wording). Text only, 1 h.
2. **Dubbing eye test**: P13's existing 36x4 clips (official, m7, m14, m24), randomised sides, hidden labels, 3+ rater volunteers, 24 pairs, pre-registered rubric (sync, realism). 0 GPU, ~15 min per rater.
3. **Real second/third/fourth faces**: the 5 real speakers + consenting people; rerun P13 (26 min GPU per face) and P1/P12 core. Satisfies rule 16. ~2 h unattended.
4. **Mechanism of the sync penalty**: footage with listening/closed-mouth source vs speaking source, tight vs official vs full-lower-face; add jaw/chin motion measure. ~1 h GPU.
5. **Rebuild the closure metric**: speech intervals from word spans (not CTC spikes), per-face D from all speech frames, report ECDF of depth per arm instead of a single T_fail, calibrate on >=200 real events from >=10 speakers, put the script in the repo, hand-label 100 generated mouth frames to check MediaPipe. CPU, ~1 day.
6. **Reconcile 0.7% closed vs 91% of events <0.05** on identical clips and re-state the "closure" narrative. CPU 1 h.
7. **Re-analyse P1** with ratio of failures/s (hard/easy) and counts; drop the 0.5 threshold. CPU 15 min.
8. **Noise floor**: run each of 20 sentences twice (and once with a different encode) to quantify GPU/encode variance in LSE-C and failed share. ~30 min GPU.
9. **Objective image metrics in the paired setting** (ground-truth real frames): mouth-region LPIPS/DISTS, temporal consistency, official vs tight at full size. CPU/GPU ~2 h.
10. **Process hygiene**: commit pre-registrations before the first run, log P1-P13 in the ledger, add audit notes to the journal, copy `pairs.tsv`/`details.csv` into `results/`, flag broken ledger rows. 2 h.
