# F3 - Small-n human study design (2026-12-21)

Scope: 1 owner + up to 5 volunteers, 3-s talking-head clips, EUR 0. Read-only research; nothing run, downloaded or edited. Tags: [read page] opened it, [abstract only], [snippet] search-result text only, [inference] my reasoning. All arithmetic was done in a scratch Python script (exact binomial sums); formulas are shown.

## 0. Bottom line (6 lines)
1. With 18 clips the unit of evidence is the **clip**, not the vote. Raters beyond ~3 mostly buy robustness to rater quirks, not more power.
2. 18 clips can detect only a big effect: a clip-level sign test needs 14/18 (p = 0.031 two-sided) and has 52% power if the true clip-win probability is 0.75 and 88% if 0.85 (exact binomial).
3. Generalising to "raters in general" is nearly impossible with <=6 raters: even 6/6 raters agreeing gives two-sided p = 2 x (1/2)^6 = 0.031; 5/6 gives 0.22. State the claim as "this panel, this presenter".
4. Do not peek. Fix the panel, collect everything, then unblind once (the cheapest honest "sequential" design).
5. MOS is out; forced-choice pairs are in. 6 raters on a 5-point scale give a 95% CI half-width of ~1.05 MOS points if SD = 1 (t(5)=2.571; 2.571/sqrt(6)) [inference, SD assumed], too wide to separate "good" from "fair".
6. The owner designed the arms and can spot them by skin texture: treat the owner as a flagged rater, not as blind evidence (E6 audit made the same point).

## 1. Designs that give defensible "A looks better than B"

**1.1 Two-alternative forced choice (2AFC), randomised.** Same audio, same crop, same encode in both arms. Side (left/right or first/second) assigned by a seeded permutation per rater, each pair shown once in each orientation. This cancels side bias and lets you estimate it (intercept on position). Add **null pairs** (same clip both sides): with 20 null trials, a rater giving >=15 or <=5 for one side is flagged (two-sided binomial, 0.05) [my calc: n=20 critical 15/5; n=30 critical 21/9]. Add 4 **anchor pairs** (real vs. an obviously degraded copy, e.g. heavy blur or an 8-frame audio shift) to detect inattention; D5 recommends the same [read repo].

**1.2 Repeated trials are not independent trials.** The same rater seeing the same pair twice (swapped sides) measures test-retest and cancels position bias, but adds far less than 2x information. If within-rater-within-clip correlation is rho_w, effective multiplier = r / (1 + (r-1) rho_w); r=2, rho_w=0.5 gives 2/1.5 = 1.33 [inference; rho_w not measured].

**1.3 Analysing clustered data (votes nested in raters AND clips; crossed, not nested).**
- Full model: logit P(tight chosen) = b0 + position + u_rater + v_clip. With 5-6 raters the rater variance is hardly estimable (singular fits are common) [inference]. Use it as a sensitivity analysis, not as the primary.
- GEE / cluster-robust errors: asymptotic cluster-robust tests over-reject with ~5-30 clusters; bootstrap-t / wild cluster bootstrap fixes much of it, even with as few as 5 clusters [snippet, Cameron-Gelbach-Miller 2008, REStat]. But a Rademacher wild bootstrap over G=5 raters has only 2^5 = 32 weight patterns, so the smallest attainable two-sided p is about 2/32 = 0.0625 > 0.05 [inference]. With 6 raters it is 2/64 = 0.031.
- **Recommended primary (small-n friendly): one number per clip, exact paired randomisation.** For clip c, s_c = mean over all raters and orientations of (vote for tight - 0.5). Test H0 "signs of s_c are exchangeable" by sign-flip over the 18 clips (2^18 = 262,144 patterns, enumerable exactly). Inference is conditional on this panel; clips are the random sample. Sensitivity: sign test on clips (14/18 needed), cluster bootstrap resampling clips, per-rater win rates + exact sign test over raters, and a crossed bootstrap (resample raters and clips independently, usually conservative [inference/memory]).
- Pre-specify rater-level consistency as a descriptive criterion, e.g. "at least all but one rater have win rate > 0.5".

**1.4 Several conditions (4+): Bradley-Terry / Thurstone / Elo.** Bradley-Terry (BT) and Thurstone Case V give very similar solutions; Perez-Ortiz & Mantiuk add outlier analysis, CIs and a prior that lowers error with few observers [abstract only; snippet]. Their toolbox README says bootstrap CIs on scale values should not be used to infer significance of a difference [snippet]; test contrasts with the paired method in 1.3. Elo is order-dependent and has no use for a fixed batch [inference]. With 4 arms there are 6 pair types; 6 x 18 clips x 2 orientations = 216 trials per rater (~50 min), too much. Use a **star design** (every arm vs. the baseline, 3 pair types) or a balanced incomplete block (each rater sees a random third of pair types, each type covered equally across raters) [inference]. A prior or regularisation is needed because a 18/18 record makes the BT MLE infinite [inference].

**1.5 "Same" option.** Davidson (adds a tie parameter) and Rao-Kupper models exist for three-outcome data; the simple alternative is a tie = half a win [snippet]. Recommendation: **forced choice (no tie button) plus a "guessing / no visible difference" tick box** [inference]. Primary analysis uses the forced choice; the tick rate is reported (a high rate is itself a result, "hard to tell apart"). Sensitivity: drop ticked trials; recode ticked as 0.5.

**1.6 Order, fatigue, blinding.**
- Randomise trial order; first 3 trials are unscored warm-ups; include trial index as covariate and compare first-half vs second-half win rates.
- Cap a session at ~12-15 min (about 45 trials at ~14 s: 2 x 3 s clips + decision) [inference; no fatigue source read]; two sessions beat one long one.
- Different questions in separate blocks, block order randomised per rater (asking "which follows the audio" after "which is sharper" primes attention) [inference].
- **Blinding by texture cannot be made perfect.** Do a post-hoc **blinding check**: after the trials, ask each rater to say which arm they think is the tight paste on 6 pairs; report accuracy against 0.5. Prefer naive volunteers who do not know the hypothesis; label the owner's votes separately [inference].
- Hidden duplicates: 4 exact repeats (same orientation, spaced >=10 trials) estimate pure test-retest noise.

**1.7 Sequential testing so we can stop honestly.**
- Wald SPRT on clip-level outcomes (H0 p=0.5, H1 p=0.7, alpha 0.05, beta 0.2). Boundaries A = ln((1-beta)/alpha) = ln 16 = 2.77, B = ln(beta/(1-alpha)) = ln(0.2/0.95) = -1.56. Per win +ln(0.7/0.5) = +0.336; per loss ln(0.3/0.5) = -0.511. Expected sample size under H0 ~ [0.95(-1.56) + 0.05(2.77)] / [0.5(0.336) + 0.5(-0.511)] = (-1.34)/(-0.0872) = 15.4; under H1 ~ [0.8(2.77) + 0.2(-1.56)] / [0.7(0.336) + 0.3(-0.511)] = 1.91/0.0823 = 23.2 (Wald approximations; my arithmetic). Needs independent trials, so apply it to clips (one outcome per clip), not votes, and truncate at the available number of clips [inference].
- Warnings [read page, Stefan et al. 2022, first 100k of 125k chars]: SPRT's efficiency assumes the assumed effect is right; Wald's thresholds can over-control error; if the true effect is smaller than assumed the false-negative rate rises; sequential Bayes factors are the more robust relative (Schonbrodt-style, thresholds like 3 or 10 [snippet]). That paper covers t-tests; binomial specifics not found.
- Alpha spending: Pocock with 3 looks = 0.0221 per look; O'Brien-Fleming spends very little early [snippet, Lakens]. With discrete 18-clip outcomes, 0.0221 needs 15/18 (p = 0.0075; 14/18 gives 0.031). Bonferroni for 3 looks would be 0.0167 [arithmetic].
- Practical rule [inference]: looks only at pre-set rater counts (e.g. after 2, 4, 6), analyst blind to arm labels until each look, stop only for "all remaining outcomes can't change the verdict" (futility/determined). Otherwise fixed panel, single unblinding.

## 2. Standards and what labs actually did

- **ITU numbers.** BT.500 asks for >=15 observers, P.913 >=24 [snippet; also D5]. P.913 was deleted 2024-02-02 with its content folded into P.910 (10/2023), which contains pair comparison [snippet]. A Wikipedia-style overview says anywhere between 4 and 40 is allowed by ITU guidance [snippet]. I could not read the BT.500/P.910 PDFs (compressed streams), so numbers are unverified.
- **BT.1359 (sound/vision offset).** Search text gave inconsistent figures (about 30 ms late / 22.5 ms early) [snippet]; from memory the detectability thresholds are about +45 / -125 ms and acceptability about +90 / -185 ms [unverified memory]. At 25 fps one frame = 40 ms, so the constant "+1 frame" SyncNet offset in our logs sits near the detectability edge. Do not cite until BT.1359-1 is opened.
- **Which method fits.** BT.500 DSIS/DSCQS and P.910 ACR/DCR need a trained 15-24+ panel and measure absolute impairment; we want a ranking of two near-identical variants by 6 people: **pairwise** (P.910 PC-like). MOS: n=3 -> half-width 4.303/sqrt(3) = 2.48; n=6 -> 1.05; n=15 -> 0.55; n=24 -> 0.42 (SD=1 assumed).
- **Lip-sync papers.** MuseTalk: 10 participants, 36 unsynced audio-video pairs, 360 ratings, 5-point scale on visual quality, identity, lip sync; table of means only, no SD, tests or CI [read page, arXiv 2410.10122v3]. In that table LatentSync beat MuseTalk on lip sync (4.07 vs 3.77), though the text says most raters favoured MuseTalk on all three; the table and sentence disagree. Wav2Lip: 14 evaluators on a real-world set [snippet]. EfficientSync: 25 participants, pairwise [snippet]. "Beyond Lip Sync": 22 raters, 8 systems, 40 identities [snippet]. HighSync 10 raters x 50 clips; THEval 3,519 ratings, alpha 0.74 [D5, read page]. I found no human study in the LatentSync paper (not verified). So 6 raters is below ITU practice but not far below the lip-sync literature; **no surveyed paper reports intervals or tests**, so reporting a clip-level CI is already above the norm [inference].

## 3. Validating a proxy judge (mouth-crop MUSIQ / DISTS / LPIPS / SyncNet / ATTN)

- **Unit: the pair.** Human label per pair = fraction of votes for A (graded) plus the forced-choice winner. Proxy label = sign of its score difference.
- **Metrics.** (a) Soft 2AFC (BAPPS style): r*r_hat + (1-r)(1-r_hat), partial credit for split votes [snippet, LPIPS paper; also 2110.08521]. (b) Decisive-pair accuracy: only pairs where humans are clear [snippet; LPIPS 69.8% on all pairs vs 92.4% on all-agree subset]. (c) Kendall tau-b between proxy difference and human margin; pairwise accuracy is a linear rescaling of Kendall tau; Kendall tau is noisy on noisy gold pairs [snippet]. (d) Calibration: logistic regression of human choice on standardised proxy difference; report slope and CI (ECE is meaningless at n<100).
- **Ceiling.** Humans themselves agree ~73.9% on BAPPS 2AFC [snippet]; compute our split-half rater agreement first. A proxy cannot beat its labels.
- **n needed (exact binomial, vs 0.5, alpha 0.05 two-sided):** 18 pairs need 14 correct (0.78); 30 need 21 (0.70); 60 need 39 (0.65); 90 need 55 (0.61); 150 need 88 (0.59). Wilson 95% CI for 9/18 is 0.29-0.71. So 18 pairs can only prove a strong proxy; the realistic output is a CI, not "validated".
- **Leave-one-out.** Leave one clip out (and one arm family out) whenever a threshold or a combination weight is fitted; keep <=1 fitted parameter per ~10 pairs [rule of thumb, inference]. For single fixed metrics no fitting means no LOO.
- **Degradation ladder first** (frame offsets, mouth blur, silent audio): a metric must be monotonic there before it is compared with humans (D5, [read repo]).
- **Between-arm vs within-arm validity (key trap).** A metric can separate arms (tight vs usual paste) and still carry no information about which of N candidates from one arm is best. For best-of-N you need **within-condition** rank agreement on candidates generated from the same audio [inference].
- **Avoiding circularity in best-of-N.** Optimising against an imperfect proxy degrades the true score past some point, for both best-of-n and RL [snippet, Gao-Schulman-Hilton 2210.10760]. Controls: (1) fit/threshold the proxy on set S1, run the human test on a fresh S2 chosen before selection; (2) never report the selection metric as evidence of improvement (selected by SyncNet, don't claim SyncNet gain; the report already notes LatentSync was trained against it); (3) human test = selected-by-proxy vs random-pick vs worst-by-proxy, N = 2, 4, 8, plotting human win rate against N; (4) keep N small; (5) pre-register the proxy and its threshold.

## 4. Pre-registration for a tiny project

**Freeze before any rater sees anything:** protocol text, analysis script, randomisation seed + the generated trial lists, SHA-256 of every stimulus file, exclusion rules, the claim table. Commit them in one commit and record its hash in the protocol. Git timestamps are editable and the E6 audit already found a pre-registration committed after the run [read repo], so also lodge the protocol hash in a third-party timestamp (OSF registration or AsPredicted, both free [snippet; AsPredicted is 9 questions, time-stamped PDF, private until released]). The owner's pushes are blocked by the sign-in popup: OSF upload by hand is the fallback [inference].

**Confirmatory vs exploratory.** Two primary outcomes (Q-real, Q-follow), Holm-adjusted at 0.05: smallest p vs 0.025, next vs 0.05 [inference]. Secondary: descriptive only. Anything else = exploratory, labelled. For larger families (e.g. 6 proxy metrics vs eye) use Benjamini-Hochberg at FDR 0.10 and say it. Always ship an **analysis log**: the script prints every test it runs; add a mini "multiverse" table (4-6 spec variants: ties as 0.5 vs dropped, owner in/out, anchors-failers in/out, sign test vs randomisation test) and say whether the direction holds in all.

**Paste-ready template**
```
TITLE: Dubbing pairs, usual paste vs tight paste, one presenter (date, commit hash)
1 Question: Do raters pick tight-paste over usual-paste on (Q1) looks real, (Q2) follows the voice?
2 Hypothesis (directional, Q1 only): tight preferred. Q2: two-sided (E6 predicts a sync cost).
3 Data collected yet? NO. Stimuli frozen; sha256 list in stimuli.sha256
4 Design: 18 pairs x 2 orientations + 4 null + 4 anchors + 4 exact repeats per block; blocks Q1,Q2 in random order; seed=____
5 Panel: owner (flagged, non-blind) + N volunteers (naive). Target N=__; stop only when all invited raters finish or 7 days pass.
6 Outcomes/analysis: per-clip mean margin s_c; exact sign-flip test over 18 clips; Holm over Q1,Q2; alpha 0.05.
7 Exclusions: rater with >=2/4 anchors wrong; null-pair side bias flagged -> kept but reported; trials <1 s dropped; nothing else.
8 Sample size/stopping: fixed panel, single unblinding; no efficacy looks.
9 Other: sensitivity list (tie handling, owner out, cluster bootstrap by clip); exploratory results labelled; negative/inconclusive results reported with CI.
```
**Analysis-script outline (plain text)**
```
load trials.csv (rater, clip, orientation, block, choice_side, guess_flag, rt)
map choice_side -> chose_tight using trial list; QC: anchors, nulls, repeats
per rater: win rate, consistency across orientations, QC verdict
per clip: s_c = mean(chose_tight - 0.5); exact sign-flip p (2^18) ; sign test p; Wilson CI of win share
Holm over {Q1,Q2}; print every p; blinding-check accuracy vs 0.5
sensitivity: guess dropped / =0.5 ; owner out ; QC-failers out ; cluster bootstrap by clip (10k) ; GLMM if converges
write results/f3_*.csv + log of all specs run
```

## 5. Recommendation for the next test (18 dubbing pairs, 3-s clips, 1 presenter)

**Run.** Static HTML page or local script showing two clips one after the other (sound on), max 2 replays, seeded order (jsPsych is MIT-licensed [read page in D5]; hosting terms unverified). Per rater: Block Q1 "which mouth looks more like a real person talking" and Block Q2 "which mouth follows the voice better", block order randomised. Each block = 18 pairs x 2 orientations (36) + 4 null + 4 anchor + 4 exact repeats = 48 trials; 96 per rater ~ 22 min [48 x 14 s per block], delivered as two sessions. First 3 trials of each session are warm-ups. Raters answer alone, no discussion; results returned as a CSV.

**Compute.** Per-clip margin s_c; sign-flip randomisation p per question; Holm; per-rater win rates; Wilson CI for the share of clips won; QC (anchors, nulls, repeats, blinding check); sensitivity variants.

**Power reality (exact).** True clip-win probability 0.75 -> 52% power for 14/18, 31% for 15/18; 0.85 -> 88% / 72%; 0.90 -> 97% / 90%. So a null result is mostly "can't tell". If 18 more pairs can be built (P13 has 36 sentences), 36 clips needs 25/36 (0.69) to reject [exact]. Design-effect table for the vote-level view (normal approximation, n = clips per rater, 80% power, 5% two-sided; MDE = true per-vote win rate detectable). Scenario A = panel fixed, clips random, DE = 1 + (k-1) rho. Scenario B = raters random, DE = 1 + (n-1) rho. ICC range 0.1-0.3 is assumed, not measured:

| raters k x clips n | A: rho .1 | A: rho .3 | B: rho .1 | B: rho .3 |
|---|---|---|---|---|
| 1 x 30 | 0.75 | 0.75 | n/a | n/a |
| 3 x 30 | 0.66 (n_eff 75) | 0.68 (56) | 0.78 (23) | 0.90 (9.3) |
| 5 x 30 | 0.63 (107) | 0.67 (68) | 0.72 (38.5) | 0.83 (15.5) |
| 6 x 30 | 0.63 (120) | 0.66 (72) | 0.70 (46) | 0.81 (18.6) |
| 1 x 18 | 0.81 | 0.81 | n/a | n/a |
| 6 x 18 | 0.66 (72) | 0.71 (43) | 0.72 (40) | 0.81 (17.7) |

Sanity checks: independent-trial n for 80% power is 30 / 49 / 90 at 0.75 / 0.70 / 0.65 (exact; normal 28.9 / 46.6 / 84.8). Example: 5 x 30, A, rho .3: DE = 1 + 4(0.3) = 2.2, n_eff = 150/2.2 = 68. B, rho .3: DE = 1 + 29(0.3) = 9.7, n_eff = 150/9.7 = 15.5. Reading: raters help only if you believe the preference is shared across clips; population-of-raters claims need far more than 6 people.

**Claims allowed by outcome (per question, after Holm, QC passed):**
- Significant, tight preferred, >=5 of 6 raters (or all-but-one) leaning tight: "On this presenter's 3-s clips, this panel of N preferred the tight paste on Q." Not allowed: "viewers", "other faces" (rule 16 needs >=4 faces), "better sync" if only Q1 passed.
- Significant, usual paste preferred on Q2: "tight paste costs perceived audio-following here", which confirms the P13 LSE-C drop with human eyes; report as the headline negative.
- Not significant: "inconclusive at n=18 clips" plus the CI. Never "no difference"; an equivalence claim within +-0.10 of 0.5 would need ~96 independent trials (1.96 x 0.5 / 0.10)^2 = 96; +-0.15 needs ~43 [arithmetic].
- Owner-only (no volunteers): label "single-rater, unblinded in practice, exploratory"; may not enter the claims table above WEAK.
- Wrong direction or QC failures (null side bias, anchors failed): report and fix the instrument before more tests.

## What I could not verify
- The numeric observer minimums in BT.500 (15) and P.913 (24): only search snippets; BT.500/P.910 PDFs unreadable by the fetcher.
- BT.1359 thresholds (snippet figures contradict my memory); sign conventions.
- Whether LatentSync's paper contains any human study; Wav2Lip's exact protocol (14 evaluators is from a snippet); how 360 ratings arise in the MuseTalk study (36 x 10 but six methods compared).
- Small-sample GEE corrections (Mancl-DeRouen, Fay-Graubard) and Webb weights for wild bootstrap: names only, not checked.
- Binomial-specific sequential Bayes factor designs (Stefan et al. is about t-tests; last 25k characters unread).
- The ICC values 0.1-0.3 are assumptions; no ICC has been measured on our raters. Fatigue limits and the ~14 s per-trial time are my estimates.
- Whether OSF/AsPredicted terms and a free tier fit this project (not opened).
