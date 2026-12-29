# Research report: talking-head video on a laptop (master file)

Living document. Everything done so far, with the numbers, the verdicts and the limits, so it can be turned into LinkedIn posts or a paper later.
Source of truth behind it: `docs/JOURNAL.md` (day by day), `docs/research/` (protocols and detail), `results/` (numbers and the run ledger), `harness/` (code). Every number below comes from a file there.
Last updated: 2026-12-18 (late). Update rule: after every test, add a dated line to section 9 and move any claim in section 7 if its status changes.

How to read the labels:
- **[measured]** a number from our own run. **[eye]** the project owner's blind or side-by-side judgement. **[unverified]** a claim about someone else's work we did not read at the source.
- **One person's footage, one run** unless said otherwise. Nothing here is proven for other faces.

---

## 1. Summary

**Question.** Can a real talking-head clip have its mouth redrawn for new speech (English and Spanish), well enough for picky clients, on one ordinary laptop (RTX 2080 Super, 8 GB, EUR 0 budget), and eventually on weak hardware?

**Where we are.** Video and identity look good with free models. The mouth does not yet pass a demanding eye. After four rounds of tests we know much more about why, and we have one lead that clearly improved crispness: **replacing the generated mouth with a real mouth picked from the person's own footage**. It is not yet realistic because the mouth twitches and shifts shape between frames. Work now focuses on making that choice smooth and context-aware.

**Headline findings (all preliminary, one face):**
1. Automatic scores and the human eye disagree, repeatedly. Several of our own metrics gave wrong answers. (Section 7, claims A1-A4.)
2. Fine-tuning MuseTalk on one person did not beat the untrained model by eye, and one version learned a shortcut that fooled our test. (B1-B3.)
3. Most of the mouth blur is lost inside the model, not in the image compressor. (B4.)
4. Adding real detail on top of the generated mouth fails (lips double, twitching). Replacing the mouth by a real one is clearly crisper by eye. (C1-C3.)
5. A cheap, mild, time-smoothed sharpening of MuseTalk's own mouth never lost to plain MuseTalk and is the standing baseline. (C4.)

---

## 2. Setup

- **Hardware:** Windows 11 laptop, RTX 2080 Super (8 GB video memory), 32 GB RAM, about 38 GB free disk. Temperature guard: a job is frozen at 87 C and resumed at 78 C.
- **Models:** MuseTalk 1.5 (draws the mouth in one pass at 256 px) and LatentSync 1.5 / 1.6 (refines over several passes). Open weights.
- **Footage:** (a) a 6-second stock face clip, test only, never shown publicly; (b) 13 minutes of one adult presenter (Steve Kaufmann, Wikitongues, CC BY-SA 4.0; English and Spanish), used for per-person tests. Clips with words he did not say stay private; (c) 7 real speakers, 20 seconds each, for calibration.
- **Judges:** SyncNet (automatic lip-sync), our own metrics, and the **project owner's eye** (single rater; the final judge by our rules). Not yet: several blind raters.
- **Rules:** `docs/RESEARCH_RULES.md` (pass rules before running, at least 30 items per condition, controls, wrong-audio control, independent audit, owner's eye final).

---

## 3. What we measure, and how trustworthy it is

| Measure | What it says | Trust |
|---|---|---|
| Sync score (SyncNet LSE-C/LSE-D) | Do lips and sound match | Biased toward models trained on SyncNet (LatentSync). Misses teeth and blur. |
| Lip closing on B/P/M (our own) | Do lips actually close on those sounds | Noisy (5-20 events per clip). The first version produced a wrong claim (section 8). Version 2 uses isolated events and a threshold from real speakers; not fully validated. |
| Mouth sharpness (Laplacian variance vs real) | Fine detail in the mouth area | **Easy to inflate**: plain sharpening scores 1.3 against 0.3 for plain MuseTalk, and a random real mouth scores 0.68. Never a pass criterion. |
| Mouth follows real mouth (correlation of lip opening) | Does the drawn mouth open and close when the real one does | Fine for timing of opening only. **Hides twitching and shape shifts** (owner saw "much worse" than 0.59). |
| Wrong-audio control | Same test with unrelated audio; a model that listens must fall to about 0 | Strong check against shortcuts. |
| Donor changes per second | In real-mouth methods, how often the borrowed mouth jumps to another place in the footage | Good diagnostic of flicker, not enough alone (see C2). |
| Flicker vs real footage | Frame-to-frame change inside the mouth area relative to real video | 1.0 = same as real. Below 1 can also mean frozen. |
| Shape jerk (new, P7b) | Second difference of lip opening, width and the whole lip contour, vs real | Being validated against the owner's verdict. |
| **Owner's eye** | Looks real or not | Final. One rater, so no claim about other people. |

---

## 4. Experiments in order

### Round 1: baselines (2026-12-15/16)
- **R1.1 MuseTalk 1.5 on 10 sentences (5 EN, 5 ES), stock face.** Runs fp16 on 8 GB. Owner: lips below 5/10, identity and video fine. Files `docs/research/02-musetalk-results.md`.
- **R1.2 LatentSync 1.5 on the same sentences.** Sync confidence 7.32 / 6.60 (EN/ES) against MuseTalk 5.75 / 4.58 [measured]; closure gap 0.39 / 0.45 against 0.75 / 0.79. Owner: teeth look strange, no score catches this.
- **R1.3 Voice vs model.** Six voices on the same Spanish text: voice changes sync by up to 1.6 points, closure stays 17-25% for all. So the closure problem is the model, not the voice (one sentence pair, indicative).
- **R1.4 Cheaper LatentSync.** 5 passes instead of 20 and 8-bit weights keep the sync and closure scores; peak GPU memory 6.7 to 2.2 GB; eye sharpness 0.47 to 0.87 of real after fixing the paste-back and encode; **4x fewer passes** at equal scores (an earlier "7x" claim was withdrawn). LatentSync 1.6 (512 px): modest visual gain, 2-3x slower. CPU only: about 13 minutes per 3-second clip. Files `docs/research/07-overnight-results.md`, `results/ledger.csv`.

### Round 2: fine-tuning one person (2026-12-16/18)
- **F1 Fine-tune run 1** (small add-on + last layers, 4,000 steps, 3.5 h). The paired test looked great (mouth follows real 0.63 to 0.82) but with **wrong audio** it still followed (0.30/0.19 against about 0): the model read the **crop shape** (MuseTalk cuts the crop at the chin, so an open mouth makes a taller crop). In real dubbing it got worse: follows new speech 0.69 to 0.50, copies old footage 0.15 to 0.52 [measured]. Withdrawn as an improvement.
- **E1 Crop variants, no training:** no variant improved mouth detail; tight crops copy the old footage and add a double chin.
- **E2 Audio-only mouth-opening model** (0.19M weights, never sees the face): matches his real mouth at **0.72 / 0.70** against untrained MuseTalk 0.63 / 0.61 (EN/ES). Learning curve levels off near 8 minutes of footage; 2 minutes already match MuseTalk. Opening only; one person.
- **E3 / E5 / E4 fine-tunes with a chin-free crop** (E3 standard, E5 mouth-first order, E4 with a lip-sync judge at batch 2, 6000 steps). Paired test: shortcut gone (wrong-audio about 0). Dubbing (follows new speech / copies old footage / mouth detail): untrained 0.694 / 0.024 / 0.149; E3 0.718 / 0.078 / 0.109; E5 0.733 / 0.072 / 0.106; **E4 0.762 / 0.051 / 0.093**. Mouth sharpness vs real: 0.31 (untrained), 0.37, 0.37, 0.31. So sync-judge training improves timing and blurs the mouth. **Owner's blind eye picked the untrained model over all fine-tunes** (English clip).
- **Ceiling test:** a real frame passed through the image compressor alone keeps 0.77 of the real mouth sharpness while the models give 0.31-0.37, so the blur is mostly **inside the model**.
- Round 2 physio script clips were **not valid evidence** (looped 6-second face, too few events); redone as the planned test P1.

### Round 3: real-mouth methods (2026-12-18)
Base for all: untrained MuseTalk on 750 held-out frames (375 EN + 375 ES, 30 one-second blocks), same wrong-audio set.
- **P5 detail transfer** (add the fine-detail layer of a matched real mouth on top of the generated one). Sharpness vs real (median): plain 0.31, matched 0.61, plain sharpening 0.78 (x2: 1.29), **random real mouth 0.68**. Bootstrap (30 blocks): matched minus plain +0.33 (95% 0.29 to 0.38). Mouth follows real 0.669 plain, 0.664 matched; wrong audio about 0 for all arms. Lesson: sharpness proves nothing. The 12 viewing clips were **invalid** (a different random reference picture for each frame made the mouth area jitter); withdrawn. New rule: compare each clip's frame-to-frame change with real footage before showing it.
- **P6 sequence-aware choice of the real mouth** (match a 5-frame window and pay a cost for switching donors, Viterbi). Donor changes per second 19.7 (nearest frame) to 1.47 (**92.6% fewer**, 95% range 91.3-93.8%); flicker vs real 1.41 to 1.08 (plain MuseTalk 0.69); mouth follows 0.63 to 0.66 (plain 0.65); wrong audio about 0.05. **Owner's eye: no longer fast-frame jitter, a bit more detail, but one lip goes over the other, things twitch, "you automatically know it's AI"; below the quality threshold.** The numbers passed; the eye did not.
- **Mild time-smoothed sharpening of MuseTalk's own mouth** (strength 0.7, detail averaged over 3 frames). Flicker 0.78-0.88 of real; **10 judged pairs: sharpened better 6, tie 4, plain better 0**; owner: teeth not fake, a "cheap baseline" he prefers, "not a big enough change". **Standing baseline.**
- **P7a replace the mouth** (real mouth from the footage replaces the generated mouth instead of adding detail; union mask, colour match). Flicker 1.01 vs real; mouth follows 0.59 (plain 0.65; with longer donor holds 0.44); donor changes 1.47 per second. **Owner's eye: "much crispier, I can clearly see the difference"; teeth very good; but a halo of diffusion remains around the mouth (the mask sat on MuseTalk's soft crop), and it twitches and shifts mouth shape between frames, so it still looks like AI. "Mouth follows the speech much, much worse" than the number says.** Verdict: first clear visual gain, not yet realistic.
- **P7b (numbers in; owner's eye pending)** precise, smooth replacement. r1: tight fixed-size mask pasted on the real sharp frame (removes the halo); r2: smoothed target and donor change cost that depends on how similar the old and new mouths look; r3: plus 3-frame cross-fade. New shape-jerk metric; wrong-audio check; 8 blind pairs for the owner.
- **P1 script difficulty (done: no useful effect on this presenter)** 212 clips (53 matched easy/hard sentence pairs: EN 28 pairs, ES 25; two voices each; domains real estate and physio) through untouched MuseTalk, scored by isolated B/P/M events with a fixed failure threshold (T_fail 0.61 from 44 events of 5 real speakers). Question: do scripts with fewer lip-closing sounds really reduce visible closure failures? Under 30 pairs per language, so marked **weak**. **Result [measured]:** isolated closure sounds per second easy 0.08/0.12, hard 1.05/1.15 (EN/ES); failed closures per second easy 0.007/0.012, hard 0.051/0.074; hard minus easy 0.044 (95% 0.019-0.071) EN and 0.062 (0.019-0.106) ES, far below the 0.5 needed. About 5-6% of hard-script closure sounds fail (real speakers 10% by construction of the threshold); mean normalised depth about 0.40 against 0.33 for real speakers. **Verdict: no useful effect: lips close well enough on this presenter, so script wording cannot buy much.** The earlier closure problem (depth 0.75) came mostly from the other, more expressive stock face, which supports choosing the presenter's face as a lever (P3a, not yet run). One face, one run.
- **P2 step 1 timing offset (done) [measured]:** SyncNet finds +1 frame (40 ms) on 119 of 120 untouched MuseTalk clips of this presenter, range [1,1]; real speakers 0; the earlier stock-face clips -2 (opposite sign), so it is not a fixed model lag. Step 2 (does the owner's eye prefer audio shifted by 40 ms?) not run yet; the effect is probably near the visibility limit.
- **Not yet run:** P3a faces / P3b mouth damping, P4 cross-person audio model, teeth-only detail (P7), other AIs' ideas (section 6).

---

P7b numbers [measured, same 750 frames; relative to real footage]: contour jerk plain 0.96, sharpened 0.89, P7a 1.14, r1 1.19, **r2 0.96, r3 0.90**; flicker 0.67 / 0.79 / 1.01 / 1.20 / 1.06 / 1.01; mouth follows real 0.650 / 0.649 / 0.592 / 0.656 / 0.660 / 0.633; donor changes per second 0 / 0 / 1.47 / 1.47 / 1.87 / 1.87; **wrong audio (r3) 0.10** (about 0, no leak). The jerk metric ranks the owner's verdict correctly (P7a twitchy above 1, plain below 1), so it looks useful. My own frame check: tight mask on the real frame removes the halo; skin texture around the mouth is the real footage; no visible seam or doubled lips. Caveat: these arms are pasted onto the real driver frame, the baseline's surroundings are MuseTalk's own crop, so part of the crispness comes from the real frame.

P7c [measured, same 750 frames]: longer context (11-frame window, lip-corner feature added) = r4. Mouth follows real 0.549 (r3 0.633, plain 0.650), contour jerk 0.93 (r3 0.90), flicker 1.03, donor changes 1.13/s (r3 1.87), wrong audio 0.14. **Result: fewer jumps but the mouth follows the speech worse; not better than r3 on the numbers, so not sent for viewing.** Reading: a longer window averages away the fast opening and closing that lip-sync needs; context has to enter differently (for example a short window plus a movement-direction term, or the audio predictor choosing donors).

P7d [measured, same 750 frames; owner's eye pending]: changes: mouth rotated to match head tilt; mask = tight union of generated, donor and real mouth outlines (7 px margin); mean colour match plus pull of mouth colour toward the generated mouth (donor teeth looked grey-blue); r6 = same with seamless (Poisson) blending; plus a control: **MuseTalk's own mouth pasted by the same tight mask on the real frame (base_tight)**. Results: mouth follows real: plain 0.650, sharpened 0.649, **base_tight 0.730**, r3 0.633, **r5 0.627**, r6 0.672; flicker vs real 0.67 / 0.79 / 0.80 / 1.02 / **0.95** / 1.15; contour jerk 0.96 / 0.89 / 0.96 / 0.92 / **0.93** / 1.04; donor changes 1.87/s for r3, r5, r6. **Wrong audio r5 0.174 (rule was below 0.15; r3 was 0.10): fails the strict leak rule**, likely because the tight mask outline follows the real mouth. r6 flickers more than real (1.15) so its clips were not sent. Caveat: base_tight scores higher on "mouth follows" than plain MuseTalk although its mouth is the same, so part of this metric is measurement (crisper frame, easier landmark finding); compare arms only on the same frame type. My frame check: pale patch under the nose much reduced, grey-blue teeth less, no seam visible.

**Owner's eye on P7d [eye, 1 rater, 6 clips]:** sharpened baseline vs r5: video 1 r5 "so good", almost no diffusion, follows the sound; videos 2-3 r5 better quality, teeth normal, but the movement over the overlap is unnatural (for a plain social clip he would still pick the baseline in video 3). MuseTalk's own mouth pasted tight vs r5: in 2 of 3 pairs he could not tell them apart (one had odd teeth placement and movement in both); the third he could tell and liked. **Reading: most of the visible gain seems to come from limiting MuseTalk's drawing to the mouth area (the rest stays the real frame), not from borrowing a real mouth.** Caveat: our "plain MuseTalk" arm is the raw 256 px crop; MuseTalk's own paste-back already keeps the real upper face and uses the lower half of the face, so the gain on the upper face is overstated. Control built: P8 (official-like lower-half paste vs tight paste vs tight plus mild sharpening, no donors), 4 clips sent.

**P8 (owner's eye): MuseTalk's own mouth, no borrowed mouth [eye, 1 rater, 4 clips; flicker 0.69 official-like, 0.95 tight].** Tight mouth-only paste vs MuseTalk's usual lower-half paste: tight clearly better in both clips ("excellent", little diffusion, teeth very good). Tight vs tight plus mild sharpening: no clear difference. **This is the first result that passes the owner's quality bar on a hard face (many wrinkles and skin volumes).** Interpretation: the visible diffusion comes mostly from letting the generated image replace the whole lower face. The borrowed-real-mouth method (P5-P7) is therefore not needed for the main gain, and it adds the twitching, teeth and seam problems.

## 5. What we learned about how to do this kind of research (useful as posts)
- Always run a **wrong-audio control**; a model that does as well with wrong audio is cheating (found in run 1).
- **View a clip yourself before showing it**, and compare its frame-to-frame change with real footage (random reference bug).
- **A pass on numbers is not a pass on the eye** (P6). Our metrics told us "92% fewer jumps, flicker 1.08" and the owner still saw AI.
- Sharpness scores can be gamed by plain sharpening. Use them as diagnostics only.
- Running two GPU jobs and manually suspending them wedged the card; run one GPU job at a time.
- Independent design audit before running caught a mechanical bias in our closure metric and too few samples.

---

## 6. Ideas from outside (collected 2026-12-18; claims second-hand)
Three other AIs answered a prompt we wrote (`docs/research/11-prompt-for-other-ais.md`; triage in `12-other-ai-ideas-triage.md`). **Unverified** unless we say otherwise. Agreed ideas: sequence-aware real-mouth choice (now built, P6), rigid teeth as a real asset (queued), reference-based quality score such as DISTS fitted to the owner's clicks, E4 as a controller only, closure repair with real closing gestures, product-side options (cutaways at risky moments, templates of real clips with AI voice over B-roll, scripts matched to existing footage, smaller face on screen). Traps they agreed on: more fine-tuning with sync pressure, forcing 10-18 GB models into 8 GB, generic face restorers as the fix.

---

**Novelty check (quick, 2026-12-18; details and links in `docs/research/13-novelty-check.md`):** the tight paste-back is a known design pattern (LiveSync, SyncAnyone paste only the generated region; JOLT3D notes the chin cannot change) and real-mouth retrieval is an old idea (Video Rewrite 1997). So **do not claim a new method**. What we add: measurements on a laptop, controls and negative results, and the clear by-eye win on a hard face. All second-hand claims unverified until a proper literature search.

## 7. Claims table (what we can say, with what limits)

| ID | Claim | Strength | Source | Limit |
|---|---|---|---|---|
| A1 | Automatic scores and the human eye disagree on mouth quality | Repeated, several runs | Rounds 1-3 | One rater |
| A2 | Sharpness score is gameable (plain sharpening 0.78-1.3 vs plain 0.31; random real mouth 0.68) | [measured], cluster bootstrap | `results/round3/p5_*`, `p6_*` | One face |
| A3 | SyncNet favours models trained on SyncNet | Known from the LatentSync paper [unverified by us beyond our scores] | Round 1 | |
| A4 | "Mouth follows real mouth" correlation hides twitching | [eye] vs [measured] on P7a | P7a | One rater |
| B1 | One-person fine-tuning with MuseTalk's chin crop learns the crop shape (shortcut) | [measured] with wrong-audio control | `results/finetune_run1_*` | The general shortcut idea is known (LatentSync paper, section 1); our instance is not claimed as new |
| B2 | Sync-judge training improves timing and lowers mouth detail | [measured] | `results/round2/` | One person, one run, batch 2 |
| B3 | By the owner's eye the untrained model beat all fine-tunes | [eye], blind, English clip | journal | One rater, one clip |
| B4 | Most blur is lost inside the model (ceiling 0.77 vs models 0.31-0.37) | [measured] | `results/round2/` | One person |
| B5 | Audio alone predicts mouth opening better than MuseTalk (0.72 vs 0.63) | [measured] | E2 | Same person, opening only |
| C1 | Adding real detail on top of a generated mouth gives lip doubling and twitching | [eye] | P6 | One face |
| C2 | Sequence-aware choice cuts donor switching by 92% but is not enough by eye | [measured] + [eye] | P6 | One face |
| C3 | Replacing the mouth with a real one is clearly crisper by eye than plain MuseTalk | [eye] ("clearly") | P7a | One rater, 10 clips, halo and twitch remain. Audit 2026-12-21: crispness came from pasting onto the real frame, not from the real mouth itself (see C5 and P8) |
| C5 | Limiting MuseTalk's own drawing to a tight mouth area, rest from the real frame, removes most of the visible diffusion; clearly better than MuseTalk's usual lower-face paste (2/2 clear), indistinguishable from the borrowed-mouth version in 2 of 3 pairs | [eye], 1 rater, 4+3 pairs; crop level only | P7d | The raw-crop "plain" arm overstates the gain vs MuseTalk's own paste-back. Audit 2026-12-21 (lit/E6): the pairs used the footage's OWN speech, so the real jaw/cheek motion left in the frame was in sync; under DUBBING it is not. Our P13 sync check shows tight paste lowers SyncNet confidence by 1.3 (36 of 36 sentences). Also: P8 headline = 2 clear pairs, one rater, "usual paste" arm is our re-implementation, not MuseTalk's face-parsing get_image. Read as: promising, not proven. P16 tests the jaw-motion explanation |
| C4 | Mild time-smoothed sharpening never lost to plain (6 wins, 4 ties) | [eye] | light-sharpening test | Small gain, one rater |
| D1 | LatentSync cheap setup: 4x fewer passes, 2.2 GB peak, same sync/closure scores | [measured], scores only, 10 sentences, one face, no confidence interval | Round 1 | No human check of cheap vs original. Memory result is LatentSync 1.5 (6.7 to 2.2 GB peak = 3x), the tight-paste fix is MuseTalk: do not fuse them in one sentence |
| X1 | On this presenter, script wording does not matter for lip closure (hard minus easy 0.04-0.06 failed closures per second, far below the 0.5 rule) | [measured], 53 pairs, cluster bootstrap | `results/round3/p1_*` | One face, weak pair count; other faces may differ. Audit: wording was wrong. The 0.5 failures/s threshold was unreachable; hard scripts fail about 7x more per second than easy ones (0.051 vs 0.007) but rarely in absolute terms (about 1 per 20 s) |
| X2 | Closure failures are mostly a property of the face (stock expressive face depth 0.75; this presenter about 0.40, near real speakers 0.33) | Suggestive, two faces only | P1 vs round 1 | UNSUPPORTED (audit): compares two metric versions on two footages, and the 'stock' face is the same footage as the presenter (see section 8). Needs real second faces |
| E1 | In dubbing, keeping the source jaw costs sync: tight mouth paste scores about 1.1-1.4 SyncNet confidence below the usual paste with mismatched words, 0.11 with matching words; adding the generated jaw back recovers 83% | [measured], SyncNet only, pre-set rules | P13, P17, P19, P20 | One presenter at first; P23: jaw recovery repeats on 8 more faces (0.77), mismatch-only loss only 5/8; a real-pixel jaw warp (v2) recovers 0.50 on them. 3 s clips, no human judgment; similar mask-width leakage effects are published (KeySync 2505.00497) |
| E2 | By eye, the jaw warp (v2) is better than pasting the mouth alone; against MuseTalk's usual paste it is not clearly better; 3 of 8 faces were unusable with every version | [eye], blind, one outside rater, 5 rankable clips of 8 | `results/round3/morning_ratings.csv` | 5/5 over mouth-only (p about 0.06), 3/5 over usual paste. A lead only |
| E3 | LatentSync 1.6 (guidance 1.5, closed-mouth reference) scores higher on sync than MuseTalk 1.5 + our package: LSE-C +1.79 (95 % 1.04..2.67) | [measured], SyncNet only, pre-set rule, 31 held-out clips | P32, `results/round3/p32_sync.json` | Trained with a SyncNet loss, so the score favours it; copies the original mouth more (+0.16); 5 faces, same faces as tuning; one seed; One viewer picked it in 10 of 12 decided blind pairs (two-sided p = 0.039); 2 pairs unusable (bad footage) |
| F1 | LatentSync 1.6 with 7 instead of 20 passes and an 8-bit file (1.27 instead of 5.07 GB): no average measure worse than pre-set limits, 57 % less time when the laptop stays cool, runs with PyTorch limited to 3.5 GB | [measured], 28 clips; [eye], 12 blind pairs: 3 for the original, 1 for the small one, 8 same | P54, doc 59, `results/p54/` | Known tricks combined; 6 known people, 3 s clips, one seed, one viewer; "stuck" undecided; the viewer leans to the original, also on their own clip. Not "no visible loss" |
| V1 | A copied voice for 5 to 9 s hooks on an 8 GB laptop at 2.31 GB on disk and 2.5 GB on the graphics card: 57 of 62 takes with every word right, none under 0.60 on a speaker recogniser | [measured], 7 scripts, one voice, [ear] still open | Doc 58 trials 7 to 15, `results/voice_trial15.txt` | The recogniser is not validated by ear; shrinking cost 0.013 of likeness in all (0.004 to 0.022) against the 8-bit file; scripts partly the same for choosing and testing; known open models and settings, nothing new in method |
| P1 | On small TikTok accounts, posts similar to the account's own last hit do about 50 to 70 % better than its other posts after that hit; wording, length, tags and time of day explain under 1 % of the spread inside an account | [measured], 324,977 posts, 2,096 accounts, rules fixed before, both halves | P66, `results/p66_posts.txt`, `results/p66b_repeat.txt` | Goes together, not proven cause; similarity by words only; picture and sound unseen; the attempts to break it were chosen afterwards |
| P2 | Reusing a phrase, sound or tag that was just a hit on other accounts goes with only 5 to 7 % more views, and almost as much when the others had their hit afterwards: the topic, not the moment | [measured], 421,686 posts, rules fixed before; fails the 10 % rule | P67, `results/p67_*.txt` | About 4,500 accounts visible; whole formats not measured |

---

## 8. Withdrawn or corrected claims (publish these too; they are part of the result)
- "Spanish closes lips far less than English" (7% vs 42%): flawed metric; withdrawn.
- "Small models barely move the lips": not supported against real speakers.
- "Cheap setup has the same quality": true for scores only.
- "7x cheaper": really 4x fewer passes at equal scores.
- "Fine-tune run 1 improved the model": paired scores were fooled by the crop shape.
- "Moving block borders make the biggest twitches 17 % smaller" (P41): the score counts fast speech as well as faults (P43); only the border result stands.
- First script-difficulty test (12 physio clips, looped 6-second face): invalid; redone as P1.
- First P5 viewing clips: invalid (random reference per frame).
- 2026-12-21 audit (lit/E6): 'two faces' in P12 and P13 were ONE face (`v10_stock.mp4` is the first 10 s of the presenter clip; PSNR 52 dB, same room). No test since round 1 meets the 4-faces rule. Stock-face and presenter results must not be pooled or called replication.
- 2026-12-21 audit: 'tight paste keeps sync' is NOT established; it lowers SyncNet confidence (LSE-C) by 1.3 on P13 (36/36 sentences), 1.3-1.7 on the 5 s and 10 s clips; no margin up to 24 fixes it (stock arm). Any text that says 'same sync' for the tight paste is withdrawn.
- 2026-12-21 audit: the deck/post line 'preferred in my blind side-by-sides' rests on 2 crop-level pairs on original speech (plus 3 more) and one rater; say 'by my own eye in a few comparisons'.
- 2026-12-21 audit: 'dozens of controlled tests' is about 8 numerically scored experiments with 30+ units, all on one face; say 'a series of single-face experiments'.
- Earlier sharpness reading "real detail transfer works because sharpness 0.31 to 0.61": a random real mouth gets 0.68, and plain sharpening 0.78; so sharpness says nothing.
- "Releasing memory and 16-bit convolutions change nothing in the voice program" (2026-12-25): the settings were never on, because the program ignores names without a prefix and says nothing. Tested properly on 2026-12-26 (doc 58).
- "The sample decides whether it sounds like the owner" and "takes like a stranger" (2026-12-25): both are readings of a speaker recogniser that failed its own check against the owner's ear (39 of 48 pairs, needed 41). Correct: the sample raises the score, and fewer takes fall under 0.60 (a limit chosen on 14 known takes).

---

- "A 26 s video costs $0.16 to $0.29 on a server" (2026-12-27): it charged the server for the laptop's cooling breaks. Corrected the same evening to 5 to 10 cents, calculated.
- "A speed add-on may save 40 %" (told to the owner 2026-12-27, before the practice result): the add-on gives nothing; any saving comes from plainly using fewer passes, still to be confirmed on 28 clips.

## 9. Log of updates (add a line per test)
- 2026-12-18: P5, P6, sharpening baseline, P7a done and judged. This report created.
- 2026-12-18 (late): full-size 10 s run of the tight recipe: 240 s on this laptop (224 s official), core 17 s; blind pair sent; novelty check written.
- 2026-12-18 (late): owner's eye on P8: tight paste of MuseTalk's own mouth clearly beats MuseTalk's usual paste. First clear pass. Next: full-size timing run, novelty check.
- 2026-12-18 (late): owner's eye on P7d: tight paste is most of the gain; P8 control sent.
- 2026-12-18 (late): P7d numbers in (tight union mask, rotation, own-mouth control); wrong-audio 0.174 fails the 0.15 rule; 6 pairs sent.
- 2026-12-18 (late): P7c (longer context) done: follows speech worse than r3, no gain; not sent to owner.
- 2026-12-18 (late): P2 step 1 done: constant +1 frame offset on this presenter.
- 2026-12-18 (late): P1 script test done: no useful effect (lips already close well on this presenter).
- 2026-12-18 (late): P7b numbers in (jerk metric validated against owner's P7a verdict; r2/r3 pass the numeric rules); 8 blind pairs sent; P1 clips all generated, scoring running.

---
- 2026-12-21: literature review (`docs/research/15-literature-review.md`, `lit/`): FlashLips has no code, Lip Forcing 14B needs 37-50 GB; tight feathered mouth mask is published (UniSync) so claim only 'no-training fix for MuseTalk + human test'. Full-size SyncNet: +1 frame offset, tight paste lowers confidence (4.65 vs 6.32 on 10 s). Mouth opening not smaller with tight paste; lips rarely close in the 5.5 s clip. Silent-audio test: no copying of the source mouth (corr 0.02-0.11) but lips closed only 4-5% of frames even on silence. Fast pipeline (`harness/product/tight_fast.py`): 5.5 s clip 109 s cold, 43 s with per-person cache (same VRAM 7.41 GB); output within 46 dB PSNR of the old pipeline, run-to-run noise 49 dB.
- 2026-12-21: P12 (does the reference frame decide lip closure?) done, FAILED the pre-set rule: closed-mouth reference makes failed closures slightly worse (0.164 vs 0.116, 53 sentences, 293 events per arm); open reference 0.147. Reference mouth state is not the cause. Negative result.
- 2026-12-21: independent audit (`lit/E6_independent_audit.md`) and wave-2 literature reports (E1 viewers, E3 perception science, E4 real-time stacks, E5 delivery) are in. Claims table rows downgraded as above. New tests queued: P16 (is the sync loss caused by real jaw motion staying in the frame?), P14 (audio advance 0/40/80 ms), P15 (deterministic mode vs random-sample VAE latents). P14/P15 run on the presenter only.
- 2026-12-21: P13 mask-margin sweep (288 clips, one presenter): tight paste LSE-C -1.28 / -1.06 / -0.80 vs usual paste at margins 7 / 14 / 24; pre-set 0.5 tolerance failed for all; no good middle. Details `docs/research/18-p13-mask-margin-sweep.md`.
- 2026-12-21: P16 done (150 clips, one presenter): tight paste still loses 0.78 SyncNet confidence with a FROZEN source frame (moving footage 0.90-1.39; no link to jaw-motion energy). The leftover-jaw-motion explanation is NOT supported as the main cause. Exploratory: scores were ~1 point higher in the frozen window, but that window also fixed the model's input frame (confounded; do not cite). Details `docs/research/21-p16-source-jaw-motion.md`.
- 2026-12-21: P17 done (20 windows, own speech, one presenter): tight paste costs only 0.11 SyncNet confidence (-0.03..0.24) versus 1.28 in dubbing, so the paste itself is not the cause. Not yet separated from voice type (real voice here, computer voice in dubbing): P20 queued. The +1 frame offset is mostly absent on own speech, so the earlier 'constant lag' claim is narrowed to the dubbing set-up.
- 2026-12-21: P19 (24 dubbing sentences, one presenter): adding the generated jaw/chin to the tight paste recovers 83% of the SyncNet gap (0.78-0.87), cheeks 21%; pre-set rule met. Cost: chin skin detail drops back to the usual paste's level. P21 (warp real jaw to follow the generated one) queued.
- 2026-12-21: P20 (own real voice on mismatched footage, 20 windows): tight paste loses 1.42 (1.18-1.66), so word mismatch, not the computer voice, causes the gap (own matching words: 0.11). The +1 frame offset appears mainly with the computer voice.
- 2026-12-22: P22 (fixed jaw warp + controls, one presenter): warping the REAL jaw toward the generated one recovers 0.53 (0.43-0.62) of the tight-paste sync loss with real chin skin kept (1.03); the same movements at the wrong time give -0.24, loudness-only 0.25. The warp itself is old (Video Rewrite 1997). P21's warp number is invalid (landmark bug). P23 (8 new faces, approved open-licence videos) started.
- 2026-12-22: P23, 8 new openly licensed faces (360 clips, SyncNet only): adding the generated jaw recovers 0.77 (0.70-0.84) of the tight-paste loss on all 8 (pre-set rule passed). Loss is 0.91 with mismatched words vs 0.15 with matching words, but only 5/8 faces (rule needed 6). The jaw warp recovers only 0.30 (0.07-0.47) (rule failed), worse for headset-mic speakers.
- 2026-12-22: P24, two warp fixes (upper lip held; constant movement removed) keep sync (0.50 / 0.52 vs 0.51). MediaPipe landmark module (`harness/product/landmarks_mp.py`, licence-cleaner than DWPose): 3.3% of face width mean difference, 12 ms per frame CPU; not yet A/B tested in the pipeline.
- 2026-12-22: P14 audio advance 40 ms fixes the +1 offset on 71% of clips but lowers LSE-C 0.33 (failed). P15 deterministic vs random latent sample: no difference (failed, negative).
- 2026-12-22: P18 silence-referenced audio extrapolation: w=1.5 +0.18 sync only and visible lip/teeth artefacts, w=2.0 worse (failed).
- 2026-12-22: P25 (8 new faces): warp v2 (upper lip held, constant part removed) recovers 0.50 (0.36-0.64) of the tight-paste loss vs 0.33 for v1; +0.17 (0.07-0.29). Pre-set rule passed. SyncNet only.
- 2026-12-22: P26 mic protection: sync unchanged (-0.06), does not explain the weaker warp on mic speakers. Stage profile (doc 33): landmarks + warp dominate the run time, not the generator.
- 2026-12-22: Fast pipeline with the jaw warp (`harness/product/dub_fast.py`, doc 34): same pixels as the reference steps (mouth/jaw 61-66 dB before encoding; one presenter, 3 s sentences). With the person cached and models loaded: 8-10 s for a 3 s clip (old steps about 56 s), 23-83 s for 10 s (median about 50 s). Cold start about 2 minutes, new person 2 minutes once. Not real time; laptop processor was throttled. No eye check or SyncNet on these outputs.
- 2026-12-22: Blind eye test, first outside rater: warp v2 above mouth-only 5/5, above usual paste 3/5, never last; 3 of 8 clips unusable in every version (mouth not following, mouth over microphone). Pasted-area blending is the most common complaint.
- 2026-12-22: P27, wider paste at the mouth corners (doc 35), 32 held-out clips: lip-sync unchanged (+0.02, -0.03..0.07); leftover-dot check (unvalidated) flags 17 % to 8 % of frames; corners get smoother. Eye test open, so no claim yet.

- 2026-12-22: Speed re-measured with the processor no longer throttled, same code (doc 36): 3 s clip 5.0-5.2 s, 10 s clip 15.8-16.0 s (21.4 s in one run with a heat pause), model loading 30 s. One presenter, 3 runs each, person cached.
- 2026-12-22: P28, decoding only the lower face (doc 36): decoder step 37 to 20 ms per frame, but the pre-set picture rule FAILED (one face of five, worst frame 29 dB against a limit of 35). Off by default. Sync scoring and full timing still open.
- 2026-12-22: P29, lips are drawn too dark, partly by our own colour match on beards (doc 37). Fix on held-out clips: LSE-C 4.29 to 4.35, difference +0.06 (-0.02..0.13), 29 clips, sync rule met; no added flicker. Eye test open, so no quality claim.

- 2026-12-22: P28 finished: fastest variant (lower-face decoding + half-precision landmarks) 10 s clip in 10.9 s against 16.0 s (-32 %, 5 runs each, cooled starts), sync unchanged on 32 clips, but the picture rule failed, so not adopted. Not real time.

- 2026-12-22: P30, all mouth fixes together (corners, lip colour, mild sharpening + grain; doc 38), 29 held-out clips: sync +0.00 (-0.07..0.09), no added flicker. Eye test open, no quality claim yet.

- 2026-12-22: P31/P32, slower model (LatentSync 1.6, 20 passes, about 5 min per 3 s clip) against our MuseTalk package (docs 39, 40). Ghost lips traced to guidance 2.0, reduced at 1.5 (one clip). On 31 held-out clips, 5 faces: LSE-C +1.79 (1.04..2.67), but it copies the old mouth somewhat more (+0.16, 0.06..0.27) and its lips flicker about 23 % more. Eye test open, so no quality claim.

- 2026-12-23: P32 eye test (doc 40): the owner picked LatentSync in 10 of 12 decided blind pairs (p = 0.039, pre-set rule met). One viewer.
- 2026-12-23: P33 (doc 41): the second lip edge in our clips came from our own tight paste, not from the model. Fix (bend the real frame, paste only the drawn mouth) met its three measured rules on 31 held-out clips: edge strength 2.61 to 2.31 (-0.73..-0.08), sync +0.02 (-0.12..0.25), flicker ratio 1.03. New small faults on some clips (smear under the nose, stretched beard). No eye test of its own.
- 2026-12-23: P34 (doc 42): our clip as a draft, LatentSync repaints only the last passes. 3 tuning clips: keeps our wider mouth movement with LatentSync's lip look; LSE-C 8.06 at the last 35 % against 7.55 alone. Tuning clips only, no claim.
- 2026-12-23: P35 (doc 43), the P34 combination on 31 held-out clips, 5 faces: sync tie with LatentSync alone (+0.05, -0.77..0.48; rule failed), old-mouth copying halved (-0.19, -0.30..-0.11), mouth opening +0.027 (-0.013..0.066; rule failed). Worse on one bearded face. The gain seen on 3 practice clips did not hold. Eye test open.
- 2026-12-23: P35 eye test: combination 6, LatentSync 7, no difference 3 of 16 blind pairs (one viewer, p = 1.0; rule failed). LatentSync alone stays the base. The combination keeps less fine detail above the lips (0.69 against 0.85 of real, lower on 16 of 16 clips).
- 2026-12-24: P36 (doc 44), draft only for the mouth opening, rest from LatentSync: smudging gone (detail 98 to 101 % of LatentSync's), but the mouth opens no wider (+0.0004 on 5 practice clips, needed +0.01). Dropped before the held-out test. P37: a 45 s clip runs end to end on the laptop in about 1 h; smudging slightly worse when the head moves (64 % to 59 % of real detail).
- 2026-12-24: P39 (doc 46), showing LatentSync the person's own open mouth as the example: opening 0.185 against 0.134 (real 0.211) on 5 practice clips, no loss of detail or extra flicker. Owner, blind: new 3, old 1, same 1. Exploration only; held-out test P40 (doc 47) runs the same night.

- 2026-12-24: P40 (held-out, 30 pairs, 6 people, 2 of them new): example taken from the person's own open-mouth frames at least 0.6 s away. Opening 0.206 against 0.152 (real 0.236), LSE-C +0.49 [+0.26, +0.71], no rise in copying. Owner's blind test pending; no claim until then (doc 47).

- 2026-12-24: P42 started (doc 50). A viewer spotted AI by moving cheek shadows. The owner's clip has the most model-added cheek shading movement of 7 people (2.6 against 1.1-2.0 per frame) but not more loss of detail. Two CPU paste fixes made. The owner's blind pick on their own clip was the OLD paste (fewer odd shadow changes): real-skin cheeks dropped, although "movement added by the model" had fallen from 0.97 to 0.39; total cheek movement rose from 2.25 to 2.49. Lip sharpening alone is untested.

- 2026-12-24: P41 held-out (doc 48, 28 clips, 6 people): moving the 16-frame block borders from pass to pass takes the extra jump at borders from 0.96 to 0.13 (-0.83 [-1.11, -0.57]) and the three biggest jumps from 1.39 to 1.15 (-0.24 [-0.41, -0.07]), the level of the plain model (1.14). Opening, detail, sync hold. The biggest jumps fall in 18 of 28 clips only. Audited: sound with changes (made). Blind answers open.

- 2026-12-24: P43 (doc 51, 12 clips, 6 people, weak evidence): a new random start brings the same fast mouth movements back at the same moments (0.99 [0.93, 1.02], 0 = chance). NOT LUCK. The "three biggest jumps" score cannot separate faults from fast speech (real mouths move about 40 % more), so P41's fall from 1.39 to 1.15 is no longer read as fewer visible twitches; its border result stands.
- 2026-12-24: diagnostic: LatentSync's picture compressor alone keeps 0.94 of the finest detail in the lower face, finished clips 0.64 (13 clips). The softness arises in the repainting passes.
- 2026-12-25: P44 (doc 52, 2 clips, dose test): under-reporting the noise to the model does not bring skin texture back; it is too weak up to 10 % and leaves a fixed glassy pattern from 20 %. Dropped. 40 passes equal 20 in detail (0.63 against 0.62 of real).
- 2026-12-25: P45 (doc 53): the person's own fine skin texture, bent to the made mouth, visibly returns pores, beard hairs and lip lines where the footage is sharp (2 of 6 people, and the owner). No claim until the blind test (10 pairs) is answered.
- 2026-12-25: P46 practice (doc 54, 4 clips): 10 passes against 20: LSE-C 7.67 / 7.71, opening 0.164 / 0.169, finest detail 0.767 / 0.778, 39 % less time. No claim until the 28-clip stage.
- 2026-12-25: P45 blind result (doc 53): skin texture 6, old 2, same 2 of 10 pairs, p = 0.29; owner's own clip: old, difference hardly seen. No claim.
- 2026-12-25: P47 diagnostic (doc 55, 28 clips): made mouth keeps 0.68 of real detail in slow and 0.67 in fast frames, so softness is there all the time, not mainly from head movement. The clip the owner criticised is the softest of all (about 0.5).
- 2026-12-25: P46 stage 2 (doc 54, 28 clips, 6 known people): 10 passes against 20, all seven measures inside pre-set limits; lip opening 0.205 / 0.211 (-3 %, in all 6 people), finest detail -1.4 %, border moved from offset 4 to 0 (+0.147 there, average unchanged), LSE-C 6.45 / 6.50; 45 % less time on 4 clips run back to back. Blind pairs open, so no claim yet.
- 2026-12-25: P53 practice (doc 57, 4 clips): 8-bit weights, file 1.27 GB instead of 5.07, graphics memory held 3.0 GB instead of 4.3, scores equal. No claim until held-out clips.
- 2026-12-25: practice night (4 known clips each, against 10 passes, no claims; doc 57). Leaving out the guidance run, wholly or in half of the passes: LSE-C falls 0.7 to 1.3 in all 4 clips, dropped. Computing only the lower three quarters of the picture: skin up to 13 of 255 darker, dropped. 4-bit weights: skin tint and more "stuck" texture, dropped. 7 passes on a published list (AYS, DPM-Solver++) instead of 10: opening 0.180 / 0.164, LSE-C 7.74 / 7.67, detail 0.779 / 0.767, goes on together with the 8-bit file (P54, doc 59).
- 2026-12-25: P48 practice (doc 56, 4 clips): sharper example frames raise finest detail on the softest clip from 0.42 to 0.49 at no cost, but in one clip a shirt collar turned into skin. Fails its rule; no score saw the fault, only the whole frame did.
- 2026-12-25: P46 looked at again with the stricter P54 measures (28 clips): with 10 passes the jump at block-border offset 0 grows from 0.13 to 0.28 and one of six people gets skin 1.7 of 255 lighter. "The border moved, it did not grow" is corrected: at offset 0 it grew. 10 passes would fail the P54 rules.
- 2026-12-25: P54 stage 2 (doc 59, 28 clips, 6 known people): 7 passes with the 1.27 GB 8-bit file against 20 passes with 16-bit weights. All means inside limits fixed beforehand: opening 0.219 / 0.211, LSE-C 6.56 / 6.50, finest detail 0.704 / 0.703, border average +0.019, largest skin shift 1.06 of 255. "Stuck" is undecided (interval reaches +0.041, limit +0.03). Independent audit: sound with corrections. Lips of one person (ig_valentine) never fully close with the package (closed share 0 against 0.032); block-border position 8 rises by 0.11; 4 of 6 people move slightly further from the footage in skin colour. Blind pairs and time open, so no claim yet.
- 2026-12-25: P54 time and memory (doc 59): 3 s clip 184 s in an undisturbed block against 413 and 427 s with 20 passes; a second package block was slowed by long cooling pauses (302 s), over both 42 % less time. 8 s clip runs inside 3.5 GB of PyTorch memory (whole card at most 3.7 GB), fails at 2.8 GB. On that clip softness is the same with 20 passes (0.839 / 0.837 of the footage).
- 2026-12-25: P55 (doc 60, 28 existing clips, no new ones): softness does not go with how differently the head stands in the example frame (rank correlation -0.04, needed -0.2). Idea dropped before any clip.
- 2026-12-25: P56 (doc 61, 6 clips, 3 people, practice): sharper example frames with the small version, used only where the footage has examples at least 10 % sharper: finest detail +0.03, just at the go limit, from two of six clips; lips inside limits, no new fault. Kept as default, no claim. Timing repeat of the package: 176 s per 3 s clip, 57 % less than 20 passes when undisturbed.
- 2026-12-25: P54 blind pairs: 20 passes 3, small version 1, same 8 (12 pairs, one viewer; 5 of the 8 not rated one by one; shown small and compressed twice). Drop line not reached, small version stays. On the owner's own clip, outside the 12, 20 passes won. Voice trial 2: one win each for calm and lively sample, calm stays; one of two calm takes was "really bad".
- 2026-12-25: P57/P58 (doc 62), owner's own clip only: the 8-bit file changes the picture 5 times less than cutting 20 to 7 passes (0.50 against 2.44 of 255). Blind, full size, 7/10/20 passes: nearly alike, 7 put last, so 10 passes + 8-bit file is the new default (one viewer, one clip, unsure; not yet checked on the 28 clips). Cheeks keep only 0.74 to 0.79 of the finest detail in all versions. Voice trial 3: 4 of 6 takes good, 2 bad; a pitch-only filter missed one.
- 2026-12-25: P59 (doc 62), owner's own clip only: a fixed cheek colour correction halves the measured redness error, own skin texture brings finest cheek detail from about 0.75 to 0.82 of the footage; blind at full size the owner sees no difference. Not taken.
- 2026-12-25: P60 (doc 63, 28 clips): 10 passes + 8-bit file against 20 passes: two values outside the limits set beforehand (worst block-border position +0.146, limit 0.10; skin of one person 1.54, limit 1.5), lip opening undecided, the rest inside. Cause is the pass count, not the file. The 7-pass package (F1) is the default again. Not audited, no claim.
- 2026-12-25: Voice trials 4 and 5 (doc 58): with scripts that carry feeling 1 of 6 takes sounded like the owner, against 5 of 8 with a calm script (one listener, takes not drawn at random). The pitch-and-speed filter failed its rule; a speaker fingerprint (ECAPA network inside the voice model) ranked 37 of 48 good/not-good pairs right, needed 41: dropped. Trial 6 (calm against lively sample, 8 takes) is out for listening.
- 2026-12-25: Voice trials 7 to 7c (doc 58), one voice, three scripts with feeling, 30 takes per arm, judged by a speaker recogniser (CAM++; owner against owner 0.87 to 0.94, six other people 0.09 to 0.50): the sample given to the voice model changes the likeness score. Calm 12 s sample 0.72 with 4 takes under 0.60 on that score; lively 11 s 0.83, lively 17 s 0.86, calm + lively 30 s 0.87, none under 0.60 on that score, 30 of 30 with the right words. Converting takes back to the owner's voice also helps a bad sample (0.72 to 0.83) but spoils words (24 of 30). Scores only, the recogniser failed as judge of single takes (39 of 48 pairs, needed 41), owner's ear open, not audited.
- 2026-12-25: Voice trial 9: a 4-bit voice file (1.89 instead of 2.70 GB, rounded twice) fails: 25 of 30 with the right words, likeness -0.07, two takes under 0.60 on that score.
- 2026-12-25: First whole chain on the laptop: text, copied voice, owner's own video, lips; about 8 minutes per 7 to 8 s hook (three hooks, processor shared with other work). LSE-C 10.0, 8.5, 9.1. Sent to the owner.
- 2026-12-25: Voice trial 11, four new scripts, 32 takes per arm: the calm + lively sample beats the calm one on likeness on every script (0.863 against 0.755, +0.108, 95 % +0.028 to +0.245; takes under 0.60 0 against 4), but misses the pre-written word rule by one take (28 of 32 right, needed 29; calm sample 29). One voice, scores only, not audited.
- 2026-12-25: Voice trial 10: a 6-bit voice file (2.31 instead of 2.70 GB) passes narrowly: 30 of 30 with the right words, likeness -0.017 (-0.029 to -0.005, limit -0.03). A first try with a smaller word table could not be loaded and tested nothing. Repeat on new scripts running.
- 2026-12-25: Voice trial 12, 6-bit voice file repeated on four new scripts: 27 of 32 with the right words (8-bit 28), likeness -0.008 (-0.021 to +0.004), none under 0.60 on that score. Taken as standard (2.31 GB), owner's ear open. One voice, not audited.
- 2026-12-26: Voice trials 13 and 14, graphics memory of the voice step (whole card, one take): 4.79 GB with the 8-bit file, 4.42 with the 6-bit one, nearly all of it in the last second when the codes become sound in one go. Decoding in 4 s pieces: 2.67 GB, likeness unchanged, but audible-size jumps at the seams (1 of 68 beyond the rule), not taken. One 10 s piece: 3.25 GB, no seam for hooks, likeness +0.001 and -0.001 on 32 and 30 same-seed takes, words the same; taken with a 10 ms fade (two takes missed an edge rule, the ordinary takes of the same seeds too). A setting of the program, not a new method.
- 2026-12-26: Image coder of the lip step stored at the 16 bits it runs at: 167 instead of 335 MB, output identical bit for bit. All models of the chain together 3.8 GB (4.4 before); programs not counted.
- 2026-12-26: Voice trial 15: joined pieces that remember the one before (a setting of the program) need 2.5 GB on the whole card instead of 4.4, with the same likeness and words on 62 same-seed takes and no rough joins beyond the control (2 of 410 both). Replaces the 10 s piece of trial 14.
- 2026-12-26: Voice trial 16: the same program without its graphics part (327 MB instead of 2.0 GB, processor only, about 36 s per take, 6.9 GB of ordinary memory): 59 of 62 takes with the right words and the same likeness, but 27 of 30 in one set where 28 were needed, so the rule is not met.
- 2026-12-26: Voice trials 17 and 18, word checker: Whisper tiny is not good enough (11 of 13 wrong takes caught, 30 % of good ones rejected); Whisper small stored at 8 bits (246 instead of 927 MB) gives the same verdict on 573 of 578 takes. One command now makes, checks and redoes a take; dry run on ten new hooks: ten that pass our own filter, not heard by anyone; takes, twelve tries. Scores only, nobody has listened yet.
- 2026-12-26: Independent audit of voice trials 7 to 18 (doc 58, end): numbers match the raw files. Not yet proven: the judges against the owner's ear. Total loss from shrinking the voice step -0.013 (-0.022 to -0.004) over 62 takes, on the hooks alone -0.018 with its bad end at -0.032. Words went one take down (57 against 58).
- 2026-12-26: Voice trial 19: takes slowed by 20 % keep words and likeness score (56 of 62 right against 57); 10 % misses the word rule by one take.
- 2026-12-26: New voice plan (doc 64) after the owner's criticism: likeness scores are no longer used to choose, because they failed against the owner's ear and because a listening study finds almost no agreement with listeners (arXiv 2610.37912). Models are to be compared blind on sentences the owner really said.
- 2026-12-26: Voice trials 20 to 22, same words as the real recording (six lines, one voice): the Qwen copy talks 1.22 to 1.25 times faster than the owner, on every line. A 46 s sample makes it worse (1.41), a 5 s sample does not help (1.22), the voice print without transcript gives 1.10 but misses its rule. CosyVoice 1.01 on average, 0.79 to 1.56 per line.

- 2026-12-26 (midday): voice trial 20 complete with VoxCPM2 and IndexTTS-2.5 (doc 64). Speed against the owner on the same six lines: Qwen x1.22, VoxCPM2 x1.16, CosyVoice x1.01, IndexTTS x0.81. Highest graphics memory 4.7 and 5.9 GB for the two new ones. Blind ear test sent, no answer yet, so no claim.
- 2026-12-26 (midday): voice trial 20 answered on 1 of 6 lines only: real recording recognised; Qwen and CosyVoice "great", VoxCPM2 "good", IndexTTS-2.5 "not even me". Too little for the written rule, so no claim. VoxCPM2 and IndexTTS dropped (a practical choice). Trial 23, a short blind A/B of Qwen and CosyVoice, sent.
- 2026-12-26 (afternoon): owner on the voice: Qwen and CosyVoice "that's me"; IndexTTS slipped into another (female) voice, missed by the word check and the likeness score. Trial 24 (24 takes, exploratory): words right 6, 8 and 7 of 8 for three ways of making variations; same hook 4.4 to 6.4 s. Clip sent, no claim.
- 2026-12-26 (afternoon): trial 24 answered, blind: Qwen with the standard sample > CosyVoice > Qwen with the lively sample; only the first "really sounded like me". Default voice unchanged. One hook, one listener.
- 2026-12-26 (afternoon): first hook with the owner's chosen voice made (6.1 s, about 6 minutes in all; sync distance 6.714, confidence 8.154). Sent.
- 2026-12-26 (afternoon): owner about `hook_laptop`: "I'd post this". First edited social video (21.8 s, 12 s of face), doc 65. P61: voice step 231 s to 44 s for four lines with identical sound for the same seeds (one take instead of four, model kept loaded); unpacking the 8-bit lip model once: identical output, 3 % faster, 2.4 GB more memory, not taken; one lip pass 1.9 s cool against 2.6 s in real runs.
- 2026-12-26 (16:00): second social video from one command (`make.py`), 17.3 s with 7.9 s of face in 592 s; sync 6.5/9.2 and 6.3/8.2. Not like-for-like with the first (about 17 min, 12 s of face); lip time per second of face unchanged at about 60 s, about 40 % of it heat (estimate).
- 2026-12-26 (16:15): first social video remade by one command, same words: 863 s against about 17 min; lips 736 s (not faster, 20 heat pauses, 3.3 s per call against 1.9 s cool). Sync of the three face lines 7.0/8.2, 7.8/7.3, 6.2/8.0.

- 2026-12-26 (evening): owner sets the format: about half talking face, half relevant pictures. Only on-screen frames are drawn now (-36 % frames in `v3`). P62: all face parts drawn as one continuous take, lip step 450 -> 340 s (-24 %), mean sync confidence -0.2 on three parts of one video (weak evidence), taken. A first export with lips 60-110 ms off was sent and replaced; timing is now checked against the voice (doc 65, section 7).

- 2026-12-27 (night): P63 and P64 (doc 66): four ways of scheduling the lip step on a hot laptop (waiting asleep plus economical processor speed, earlier freezes, many short breaths, as now). None is faster: about 17 network calls per minute, 101 to 107 W carried away at 84 C, two rounds each. Three guesses of ours were wrong. Only less energy per call (lower clock, needs an administrator) or fewer calls can help.
- 2026-12-27 (night): P65 (doc 66): each different reference frame encoded once, throw-away paste skipped: faces differ by 0.018 of 255 grey levels in the lower half (one clip of 56 frames). Taken; saves an estimated 8 % of the lip step, not yet measured on a whole video.
- 2026-12-27 (night): one body with three openings (`social/v5`): three finished videos of 24 to 26 s in 22 minutes, network 752 s of 1,038 s lip step, sync 7.5 / 7.8. Evidence on engagement collected by helpers (doc 66, section 2); nothing about viewers has been measured by us.

- 2026-12-27 (04:45): four stories with three openings each, all from one command (doc 66, section 5). With the lip program loading during the voice, a set of three videos of about 20 s takes 17 to 19 minutes from text to files. Sync distance 7.1 to 7.5, confidence 7.7 to 8.3, one score per set. No viewer has seen them yet.

- 2026-12-27 (09:00): four more stories with real public-domain photos (doc 66, section 6). One video with one opening: 797 s from text to file; sets of three 1,071 to 1,089 s. Sync distance 7.10 to 7.59 and confidence 7.64 to 8.78 for three of them; the fourth (Empire State) is weaker at 8.30 / 6.96, and 8.03 / 7.16 on other footage, so the footage is not the main cause (one pair). One score per set; no viewer has seen them.
- 2026-12-27 (afternoon): voice, trial 25 (doc 67). Seven ways to more melody, 16 lines, 32 takes each, one voice. ZONOS3-Mini with its intonation dial at 1: pitch span 11.2 against 5.7 semitones for the present voice (+5.6, 95 % +4.6 to +6.5), words right 28 of 32 for both, likeness score 0.811 against 0.834, 146 against 210 words a minute, about 1.3 GB of graphics memory. Bolder sampling does nothing. The owner's ear has not answered. Correction: the labels of the two real recordings in `voice_prosody.py` were swapped (memo 12.3, video 8.7 semitones); no earlier conclusion used them.

- 2026-12-27 (evening): owner's blind choice of doc 67 = present voice, liveliest of four takes; now standard in the video maker. ZONOS3-Mini dropped. Doc 68, trials 26 to 28 (30 takes per arm, one voice): a published emotion direction for Qwen3-TTS (arXiv 2606.05367) has no effect with our 30 s sample, +0.13 on an energy scale with a 5 s sample and +0.28 with none, where it no longer sounds like the owner (0.62). CosyVoice3 follows its own trained "very happy" sentence (+0.20, likeness 0.765 against 0.799) but hardly our own wording (+0.07). The real owner scores 0.785 by the same likeness judge on 3.5 s pieces, so the score is at its ceiling. Blind clip of three sent; ear answer open.

- 2026-12-27 (night): P66, why some posts beat their own account's normal (doc 69). One of 18 wording and length features passes (text on screen, +15 %). A trained model ranks a hit above a normal post 55.6 % of the time. Similar follow-ups to a hit: 27 % are hits again against 15 % for different ones; only 22 % of hits get one. Licence blocker found for a product: InsightFace face weights are non-commercial. First version of the learning step built.

- 2026-12-27 (night): P67, borrowing hot phrases, sounds and tags: +5 to +7 %, all below the 10 % rule (doc 70). A +305 % for eight-word lines fell apart on checking (one meme, few accounts) and is not used. First market sized: estate agents through offices and agencies; robustness 95 % / 49 %.

- 2026-12-27 (late evening): P69, Spanish with the accent of Spain (doc 72). The accent measure separates Spain from Mexico (0.98 against 0.14). An English sample gives no Spanish accent at all; a sample made in two steps gives 0.84 with likeness 0.64 and 12 of 12 lines right. Owner's ear still open; one voice, 12 lines.

- 2026-12-27 (late evening): P70 practice (doc 73), 4 clips only: 4 passes score like 7 (LSE-C 7.69 against 7.73, detail within 0.01); a borrowed speed add-on (LCM) adds nothing to that. 28-clip test queued.

- 2026-12-27 (late evening): cost of the finished 26 s video: about 1 cent of electricity on the laptop, 5 to 10 cents calculated for a rented server (`results/server_cost.txt`). Replaces $0.16 to $0.29.

- 2026-12-27 (night): P68, face finder and face points without licence problems (doc 71): passes all six limits on 28 clips of 6 people (LSE-C -0.02, detail +0.01, boil +0.04). Weak spot: more flicker inside the mouth in all 5 clips of one person (+0.22). Now the default; owner's eye open.

- 2026-12-28 (night): cheapest cloud (doc 74), calculated only: a small RTX A4000 at $0.15 an hour gives about 2 to 3 cents a finished 26 s video from 10 a day on, a free allowance covers the first about 190 videos a month. Larger cards cost more per video. No cloud card timed yet.

- 2026-12-28 (night): P70, 4 passes instead of 7 (doc 73): inside all six limits on 28 clips and for each of 6 people (LSE-C -0.07, detail -0.002, boil +0.024). 43 % fewer network calls. Owner's eye open.

- 2026-12-28 (night): P69 rounds 4 to 6 (doc 72): the owner found the Spanish voice like them "kinda", but sad. The voice copies the mood of its sample; a livelier sample raises the melody only from 5.9 to 6.6 (rule 7.9, failed). Keeping the liveliest of four, as in English, gives 7 to 15 on the first four lines of a real script, all with the th of Spain. Owner's ear open.

- 2026-12-28: **P71, two cheap ideas (doc 76, 4 practice clips).** Drawing at 448 instead of 512 pixels fails: grey blocks at the edge of the redrawn area, mouth too open, closed share 0.106 against 0.160. No silent run in the last pass stays just inside the limits (sync 7.40 against 7.69), but plain 3 passes save more and lose less (7.64), so those go to 28 clips (P73).

- 2026-12-28: 4 passes became the default after the owner saw a finished video ("it looked fine"). P73: 3 passes stay inside all limits on 28 clips of 6 people (LSE-C -0.11 against 7 passes, -0.04 against 4; restless skin +0.071, limit 0.10); waits for the owner's eye. Doc 76.
- 2026-12-28: P72 step 1: what does not depend on the words can be stored per person; stored and normal output differ by 0.01 of 255 on average. Doc 78.
- 2026-12-28: Voice trials 31 and 32: cloning from an excited synthetic copy raises energy but loses the person (likeness 0.734 and 0.694 against 0.799). CosyVoice3 with its own "very happy" wording, sped up by at most 1.2, speaks the new video. Doc 79.
- 2026-12-28: Clothes can be recoloured on the finished clip on the processor, 0.25 s per frame; one person tested. Real outfit changes (P75): rules written, no result yet. Doc 80.

- 2026-12-28: P72 step 2, two real videos of one person: the store saves 19 % of the lip step (524 to 424 s). One of three pass rules was missed (worst frame 5.1 of 255, limit 2), because the fresh comparison run placed the face differently in its last 60 frames; under an amendment written before those numbers it became the default (face no less steady, LSE-C 6.97 against 7.02). One person, two videos: weak. Doc 78.

- 2026-12-28: The owner rejected the "very happy" voice in a finished video: emotion, but not natural. Measured afterwards: middle pitch 143 to 181 Hz against 109 to 115 in four real recordings, and 4 to 14 % pauses against 0 to 2. The energy score had rewarded it and the likeness score had not seen it: an automatic emotion score is not a measure of a good voice. New target: pitch, span, pauses and pace of the person's own recordings (trial 33). Doc 79.

- 2026-12-28: Literature on short-video storytelling (doc 81): no study found that tests story structure on 20 to 30 s social clips and measures who stays; rules are borrowed from films, ads and articles. `story.py` checks a script against 14 of them before anything is made (`v14` 9, `v15` 14). Not evidence that people will watch.
- 2026-12-28: Trial 33: with conversational wording and the person's own pitch as the yardstick, likeness is 0.81 to 0.89 and pauses 0 to 6 %; the limit for liveliness was narrowly missed (7.7 of 8 semitones). Doc 79.
- 2026-12-28: P75, first look: Wan 2.1 VACE 1.3B repaints a puffer jacket as blazer and shirt over 33 frames in 6.0 GB, 1,186 s; stills look real, motion and joins not tested. Doc 80.

- 2026-12-28: Finished video `v15` (story rules, natural voice, 13 shots, 55 % face, 27.1 s): LSE-C 7.51 on the face video, 7.25 at offset 0 on the last 6 s of the finished cut. `v14` had 8.86 on its face video: other words, voice and sample, so not a like-for-like drop, but worth watching. First full make 635 s, 545 s of it lips. New step `tails.py` cuts the 0.1 to 0.3 s of street noise after each line; its first version cut the s off "ghosts", found by the word check, now fixed (all 6 lines right). Speech is 228 words a minute against our own limit of 200. Waits for the owner.
- 2026-12-28: Owner on the blazer picture: "looks horrible". P75 closed; my own reading of the stills ("look real") was wrong.

- 2026-12-28: P77 negative: compiling the lip network (torch 2.9.1, 58 blocks) makes a call 11 % slower on the RTX 2080 Super (2.14 against 1.92 s) with the same output; a newer torch alone changes nothing. Closed for the laptop, not tested on other cards. In `v15` about 43 % of the network's time was waiting for the card to cool (3.35 against 1.92 s per call). Doc 82.

- 2026-12-28: P78 negative: rebuilding every second drawn mouth from its neighbours (28 clips, 6 people, best case without the network) costs 0.53 LSE-C, and 0.38 with the fastest block kept in full (limit 0.30); opening, closure and detail stay inside. English only; not seen by a person. Doc 83.

- 2026-12-28: Spanish version of the haunted-house video (`v15es`, 30.0 s, 4 passes, store on): LSE-C 7.12 at offset +1 (English version 7.51), all six lines right, likeness 0.59 to 0.74 (English 0.78 to 0.89), 579 s from recorded lines to file. 242 words a minute, above our own limit. One video, not seen by the owner.

- **28 December, afternoon:** outfit change reopened for one last try at the owner's wish (P79, doc 84). A clothes model (FASHN VTON 1.5) on one still frame, three garments: leather jacket usable by my eye, grey jacket copied its hanger, denim failed; 42 to 57 s, 2.7 GB. Waits for the owner; nothing in motion yet. Third story video (`v16`, words in home listings) made in 477 s, lip sync LSE-C 8.21, offset 1. The word check now accepts "a hundred thousand" heard as "100,000"; before, it threw away right takes.

- 2026-12-28 (evening): the owner would post the haunted-house video; voice "definitely" theirs, but less excited than they are for an audience; pictures a little too much; clothes change closed. Trial 34 (doc 85, 16 openings, 64 takes per arm): opening lines stress words less than the owner does; a run-up sentence does not reliably help (+0.13, -0.06 to +0.30), lifting one word helps a little by design (+0.15); most of the difference is luck between takes, so openings now get 12 takes and the one with the most stress is kept. The ear has not answered.

- 2026-12-28 (evening): `v17`, the listings story with the new opening and calmer pictures, lip sync 7.08 at +1 (earlier cut 8.21; opening alone 7.63 against 6.54). Sent, not yet judged (doc 85).

- **28 December, trials 35 and 36 (doc 86), Spanish from Spain:** people will speak Spanish in their own clip, so no crossing from English. With a real Spanish sample the present model keeps the accent (th 0.72 to 0.87 for three people; one of them has 0.77 in real life), gets all words right in 29 to 36 of 36 takes (always at least once in three), likeness 0.74 and 0.79 for two outside people (real ceiling 0.93). One of three passes every rule set before. A model retrained for Spain (published 27 December) was worse in likeness for all and often stopped at once: not used. Two outside speakers only, no ear yet.
- **28 December, v17 by ear:** "super strong" video, but the opening is still "chill" and one word had the wrong tone. Picking the opening by word stress raised the number, not the excitement.

- 2026-12-28: Owner's verdict on `v18es` (Spanish, voice from their own Spanish recording): "good enough", feels like their voice, would post it; too slow to make (284 s voice, 613 s lip step). One video, one listener.
- 2026-12-28: `v18es` once more with a filled store and 3 passes instead of 4 (`v18p3`; same voice, footage, cuts): lip step 356 s against 613 s, all without the voice 442 s against 700 s, network 194 against 398 s. Two changes at once; the first run had found nothing in the store because the footage chooser took a stretch never used before (fixed: a stored stretch wins if at most 15 % more restless). 3 passes still wait for the owner's eye. Doc 87.

- 2026-12-28: Trial 37: voice checks (words, likeness, accent) on the graphics card give the same verdict as on the processor on 397 of 398 takes, 3 to 4 times faster. Default when there is room. Doc 87.
- 2026-12-28: P83 negative: the first pass of the lip network cannot be looked up from a person's earlier videos; nearest sounds explain 10 to 20 % of what the sound changes (rule 70 %). One person, six sound tracks. Doc 87.
- 2026-12-28: P85b: picture decoder without the forehead, with its normalising averages measured once on 8 whole faces and then fixed: 29 % less time for that step, mean difference 0.18 of 255 over a whole video (456 pictures), no colour shift; the same cut without fixed averages shifts the skin colour by about 1 of 255 (mean difference 1.6). One person. Default. Doc 87.

- 2026-12-28: P86 negative: leaving the forehead out of the lip network (P51) once more, now with fixed normalising averages, four practice clips: opening 0.158 against 0.176, LSE-C 7.31 against 7.69, one person's skin 2.6 of 255 off. Better than P51 but outside four limits. The first run was thrown away because it used another face finder than the base. Doc 87.

- 2026-12-28: The Spanish video from text to file in one command: 668 s (`v19es`) against 984 s (`v18es`), 32 % less, with 3 passes, full store, voice checks on the card and the cheaper decoder. LSE-C on the face clip 6.61 against 6.59, offset the same. One person, one text; 3 passes not yet judged by the owner. A quicker pasting step (27 against 64 s, pixels within 2 of 255) came after that run. Doc 87.

- 2026-12-29: Trial 39: short questions go up in only 17 % (English) and 36 % (Spanish) of the cases, and choosing among 4 takes gives a fully right take for 7 of 14 texts (rule: 95 %), so it is not used. P88: the head of the real clip follows the voice no more clearly than chance allows (0.236, 95 % limit of the control 0.242), closed. Doc 88.
- 2026-12-29: The voice is now a part that can be swapped (own model, ElevenLabs account, own recording) and there are levels light, normal, best. ElevenLabs was only tested against a stand-in server. Doc 89.

- **2026-12-29, voice sample and training (docs 90, 91):** widening the melody of a calm Spanish sample 1.6 times gives livelier speech (+1.33 semitones, 95 % +0.79 to +1.77) with words and accent unchanged (32 takes a way). Training the voice model once on 82 s of the person: no gain in English with a good sample (likeness -0.001, 27 against 30 of 30 takes right); in Spanish +0.043 (+0.024 to +0.061), partly circular. An earlier gain in English (+0.119) disappeared in the confirmation test. Noise and echo in the sample cost 0.05 to 0.18 likeness; ffmpeg's noise filter does not repair them and makes echo worse. One person, by measurement only; the owner's ear is open.
- **2026-12-29, MoneyPrinterTurbo (doc 92):** its users complain most clearly that the pictures do not fit the words. No numbers found on how its videos perform.

- 2026-12-29: Owner's verdict on the Spanish video `v21es` (livelier sample, voice trained once on the person): "way more interesting" way of speaking, no strong emotion. 27.3 s, 891 s to make, 77 % face. One listener.
- 2026-12-29: New limit: the face speaks 40 to 58 % of the words. Shots are planned by plain rules without an AI; 13 of 19 older scripts got a plan at the first try, later four new trades did too. Whether viewers prefer half face is not tested.
- 2026-12-29: Desk research: why people want AI video of themselves (doc 95) and how others make voices (doc 94). The largest survey comes from HeyGen and asked its own users only.

- 2026-12-29: Trial 45, dots.tts as a livelier reader: failed its rules. English 24 of 30 takes right against 30 of 30, likeness 0.68 against 0.79; Spanish 6 of 30 right. Only our 8-bit way of running it was tested (doc 96).

- 2026-12-29: P96, one line of a finished video changed: 240 s against 745 s for the whole video, all other voice files and drawn faces identical byte for byte, sync of the new part 7.66 against 7.83. The first run put two cards next to each other; repaired and run again without a new finding. One video, one line (doc 96).
- 2026-12-29: First video planned and made only through the connector (`the-house-in-the-mall`): 28.9 s, 745 s to make, 58 % face. Owner's verdict: "i'd probably post that house video", looks good; the story could be much better and the audience does not feel targeted.

- 2026-12-29: Trial 46, an acted take converted to the person's voice (CosyVoice3): 26 of 30 right against 23, likeness 0.76 against 0.80, melody 1.6 half tones wider (0.4 to 2.7), pitch 124.85 Hz (limit 125): passes, ear test waiting. Moving pitch and pace first, as our own desk research advised, fails on words, 17 of 30 (doc 97).
- 2026-12-29: Trial 47, the take of the line before as extra sample: fails. Likeness falls line by line in all six stories, 0.84 to 0.61 on average, without a wider melody (doc 98).

- 2026-12-29: After that verdict every script must name one kind of viewer and their worry, and the tool gives the draft back with advice if "you" is not heard by the first body line. Advice, not a stop: `v15`, which the owner would post "100 %", speaks to the viewer only at the end. One listener's opinion; effect on viewers not tested.

- 2026-12-29: Trial 48, six whole stories spoken in one go and cut into lines: fails. Likeness 0.76 against 0.84 line by line, falling further towards the end (-0.07); joins slightly smoother, melody not wider. With this model a fresh start from the real recording for every line keeps the voice (doc 98).

- 2026-12-29: First video written for one named viewer (people about to sell their home, afraid of asking the wrong price; the 12-year sale of Michael Jordan's house). Planned by the tool, 722 s in all (voice 185, lips 666 partly at the same time), 27.9 s long, 54 % face, sync 7.81 (mall video 7.83). Afterwards one drawing was redrawn by hand order (76 s): a falling price now falls instead of counting up; the planner does this by itself from now on. Still over our own rules: 216 words a minute, one picture 4.1 s, no direct request found, shot order 89 % like the mall video. Owner's verdict: waiting.

- 2026-12-29: Trial 46, ear test: the owner preferred today's voice over the acted and converted take, blind ("really bad and zesty"). Way closed. It had passed every number, melody +1.6 half tones included: a wider melody does not mean a better voice (one listener, two openings).
- 2026-12-29: Tried to make each new video's order of shots differ from earlier ones by choosing among nearly equal plans: at or over 85 % alike 13 of 18 scripts instead of 14, five exactly equal both ways. Not kept. The planner only knows two kinds of drawing; variety must come from more kinds, not from the order.

- 2026-12-29: Photos behind the cards without anybody placing them (one story, five photos): the graphics step takes 72 s with photos, 46 to 54 s with plain cards; voice, lips and face share unchanged; order of shots 78 % like the closest earlier video instead of 89 %. The search needs a looking eye: titles alone name the wrong person. Owner's verdict: waiting.

- 2026-12-29: Doc 99, what people stop for by type of customer (web research plus 353,589 TikTok posts, each against its own account). Text with "she/he/they said or did": +20 % views (13 to 28); answering a comment +25 % (16 to 35); "when you..." +12 %; tips get saved (+16 %), not watched more. Same-day correction: a first count called the +18 % "customer moments"; posts that name a customer show no gain (-23 %, -43 to +3). Captions only, no cause shown, none proven in our trades. No script rule changed yet: the owner reads two openings first.

- 2026-12-29: Script rules changed after the owner's choice (one listener, "probably b", two openings read as text): own moment first, then the speaker's own streets, famous stories last; the place is named early for local trades. Three turns and the repeated opening word are advice now, no longer a stop. No video made with the new rules yet.

- 2026-12-29: Doc 100c (from views to customers): social media is about 3 % of a typical US agent's business; 48 small accounts in our data had 319 views per typical video. Survey figures checked in the 2025 NAR report itself. Owner's decision: no AI label on the picture, a recommended line in the post text.

- 2026-12-29: Correction to the line on doc 100c: the 3 % counts only the last step before a contact, so it does not show what video does for being remembered, recommended and trusted. The owner pointed this out; the effect itself is unmeasured.
- 2026-12-29: Doc 100a (how platforms choose viewers). Our check, rerun with the same result: 247,691 TikTok posts, 1,431 small accounts, posts off the account's usual subject had -1 % views (-3 to 0). Goes together, no proof of cause; TikTok, English, data up to March 2025.

- 2026-12-29: Docs 100b (local content) and 100d (what we missed). Tool widened: eight kinds of post, and own scripts said word for word up to 160 words. Tests 53/53. Not yet judged by eye: any kind other than story and hype, and any video over 30 s.

- 2026-12-29: Doc 100e (free sources of topic ideas, any subject). Nothing built. Madrid's register is left out: its rules for automated readers are unclear.

## 10. Gaps before a paper
1. Blind ratings by several people (now one rater).
2. At least 4 faces, mixed mouth sizes and both languages (now one presenter plus a stock face).
3. A validated score for realism (DISTS-style, fitted to the owner's blind clicks) and a validated shape-jerk metric.
4. Licences and consent: footage is CC BY-SA (research use); a product needs per-client footage and consent; MuseTalk and LatentSync weights have their own terms (check before commercial use).
5. Repeats with different seeds where randomness exists.
6. A clean comparison with published numbers (we have not checked other papers' reported results at the source).

## 10b. Time and memory, 10-second clip at current quality [measured, one run, `docs/research/14-timing-10s.md`]
1080p, 250 frames, RTX 2080 Super: **240 s total with our tight paste (224 s with MuseTalk's own paste-back)**, 7.4 GB peak GPU memory. The neural core (UNet + decode) is only **17 s**; face landmarks 96 s, paste-back 83 s, encode 10 s, frame extraction 10 s, VAE encode 10 s. Landmarks and VAE encode (106 s) can be cached per person. Projection (not measured): about 45-55 s per 10-second script for a returning client after simple optimisations. This is the baseline for the speed phase.

## 11. Roadmap
- **Now:** P7b (tight mask, smoother and context-aware donor choice, cross-fade), then longer context (about half a second plus movement direction), an adaptive mask that follows the lip contour each frame, and the audio-only predictor as the controller that picks the mouth. Teeth-only detail test (P7).
- **Then:** speed and size. Make the winning pipeline fast on CPU/GPU, aiming at the edge-device level (like on-device models on phones). Measure time per second of video and peak memory for each stage.
- **Product (parked until the mouth is solved):** one-time recording session per client, real clips plus AI voice, cutaways at risky moments, scripts matched to the footage.

## 12. Where things are
- Day-by-day story: `docs/JOURNAL.md`. Protocols and pass rules: `docs/research/10-round3-protocol.md`, `docs/RESEARCH_RULES.md`. Public progress report draft: `docs/website/research-report.md`. Numbers: `results/` (`ledger.csv`, `round2/`, `round3/`).
- Code: `harness/finetune/` (fine-tuning, P5 `transfer_eval.py`, P6 `seq_transfer.py`, `light_sharp.py`, P7a `replace_eval.py`, P7b `replace2_eval.py`), `harness/eval/` (closure and sync metrics, batch generator), `harness/testset/script_bank.py`, `harness/overnight/` (guard and runners).
- Clips and keys (outside git, owner-only): `C:\Users\anaim\ai-video-work\review\` (keys are `KEY_*_private.csv`).
