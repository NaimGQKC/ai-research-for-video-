# F5 - Paper positioning (2026-12-21). Critical, read-only review

Tags: [own] = our files, read in full today. [snippet] = web-search result summary I saw today, page NOT opened. [lit-15] = taken from our own earlier literature review (agents' page reads, not re-checked by me). [inference] = my judgement. I opened no external page myself, so nothing external below is "read page".

## 1. What we have

**Solid (inside its limits: one presenter, one model family, 3 s clips)**
- Tight-paste sync cost [own]. P13: 288 clips, tight paste lowers SyncNet confidence (LSE-C) by 1.28 / 1.06 / 0.80 at margins 7 / 14 / 24 versus the usual paste; lower in 36 of 36 sentences. Same sign on the 5 s and 10 s clips. This is our most replicated number, and it is a cost, not a win.
- SyncNet offset of +1 frame on 119 of 120 MuseTalk clips of this presenter, 0 on real speakers [own]. Real, but integer-quantised and the stock-face clips gave -2, so it is not a fixed model lag.
- Silent-audio control [own]: source mouth not copied (corr 0.02-0.11), yet lips closed only 4-5% of frames on silence. One 5.5 s clip.
- Wrong-audio control caught a shortcut (chin-based crop leaks mouth opening) [own]. The mechanism itself is already published (LatentSync "shortcut learning" [snippet]; HighSync crop-height leak [lit-15]).
- Memory/time numbers [own]: LatentSync 1.5 peak 6.7 to 2.2 GB (allocator peak, ledger rows); MuseTalk 10 s clip 240 s, of which UNet 17 s. Real measurements, but the quality side of the memory claim has no human check.
- Process: pre-registered rules, wrong-audio controls, an independent audit that we accepted. Rare in this field; it is an asset for a methods-style paper.

**Weak**
- All eye evidence: one rater who designed the arms, n = 2 clear pairs for the "tight beats usual paste" headline, original speech not dubbing, "usual paste" arm is our re-implementation [own, E6 audit].
- Closure metric: threshold and speech-interval choices decide the answer (failed share 0.02-0.39 by threshold; the same 53 sentences gave 6.1% in P1 and 11.6% in P12) [own, E6].
- P12 negative result (reference frame), P1 (script wording): both depend on that metric. B5 (audio-only predictor beats MuseTalk) is partly a measurement artefact (+0.08 from frame type alone).
- Memory-recipe quality parity: 10 sentences, one face, no CI.

**Withdrawn** (report section 8): Spanish-vs-English closure gap; "tight paste keeps sync"; "two faces" (one face); "7x cheaper"; fine-tune run 1 as an improvement; "dozens of tests"; sharpness-as-evidence; "script wording does not matter" (rewording needed).

**Net**: one face, one rater, no dubbing eye test. The question a reader cares about ("does tight paste look better when the speech is NEW, and what does it cost in sync?") is not yet answered by us.

## 2. Candidate framings

### F1. Measurement note: what SyncNet-style scores can and cannot say about paste-back and offset
- Claim: for open dubbing models, SyncNet reports a constant +1 frame offset and a confidence loss that depends on paste-back, while closure and humans tell a different story.
- Closest prior: "Audio-Visual Speech Representation Expert..." arXiv 2405.04327 (SyncNet metrics sensitive to face translation/margin) [snippet]; THEval arXiv 2511.04520 (SyncNet and landmark metrics show minor or no alignment with humans; 8 metrics, 3,519 ratings, rho 0.87 for its composite) [snippet]; "A Comparative Study of Perceptual Quality Metrics for Audio-driven Talking Head Videos" arXiv 2403.06421 [snippet]; KeySync arXiv 2505.00497 (LipLeak, silent-audio leakage metric) [snippet].
- Novel vs not: "SyncNet is a weak judge" is NOT novel. The constant +1 frame on MuseTalk was not found by us or earlier agents (absence not proof) [lit-15]. The paired effect of paste-back on LSE-C is probably new as a controlled number.
- Minimum still needed: offset calibration (shift audio by -2..+2 frames on real and generated clips; report estimator error), 4 faces x 2 languages, 30+ sentences per cell, a second offset estimator (SparseSync is named in [snippet] as better than LSE-O), human sync ratings from 8+ raters.
- Venues: TMLR (below); arXiv. Odds: TMLR accept with the above ~40%; conference workshop low-medium.
- Reviewer's first attack: "A 40 ms offset is at the edge of detectability and SyncNet argmax is quantised to frames. Is it real or an estimator artefact? And who cares if humans cannot see it?"

### F2. Paste-back ablation under dubbing (recommended core)
- Claim: for MuseTalk 1.5, a tight mouth-only paste trades realism for sync in dubbing, and the size of the trade depends on how much real jaw/cheek motion the mask leaves in the frame.
- Closest prior: UniSync arXiv 2603.03882 (mouth mask, Gaussian dilate and blur, composite onto the real frame; v1 preprint, no venue seen) [snippet]; KeySync mask-input ablation (mouth-only mask: best quality, worst leakage) [lit-15]; SyncAnyone arXiv 2512.21736 and LiveSync arXiv 2610.23558 (paste only generated region) [snippet, lit-15]; JOLT3D arXiv 2507.20452 [lit-15].
- Novel vs not: mask-and-blend is NOT novel. Novel (inference): a controlled, no-training, human-rated ablation on the most-used open model, split by original-speech vs dubbed-speech source, with the leftover-jaw-motion mechanism tested (P16 and a jaw-motion measure). Nobody found doing a dubbing-vs-original split.
- Minimum still needed: 4 faces (2 Spanish), 4 arms (official get_image paste, tight 7/14/24), 15+ sentences per face, original AND dubbed audio, 8+ raters on pairwise sync and realism, 2 noise-floor repeats. About 4 x 15 x 4 x 2 = 480 clips of 3 s; GPU scale known from P13 (about 26 min per 36x4 set).
- Venues: TMLR; ACM MM 2027 technical or dataset/open-source tracks (2026 edition was Rio de Janeiro, 10-14 Nov 2026, so already past; 2027 call not seen) [snippet]; a CVPR 2027 workshop only if one on talking heads or efficient generation exists (not announced; see 5).
- Odds: TMLR ~45% if the human test is clean and the claim is narrow; a main conference ~10%.
- Attack: "Incremental over UniSync. Does it hold beyond MuseTalk? Why not LatentSync with the same paste? Raters are volunteers."

### F3. Single-8GB-GPU recipe and measured frontier
- Claim: MuseTalk 1.5 and LatentSync 1.5/1.6 can be run on 8 GB Turing at stated time/memory, with an ablation of each trick.
- Closest prior: none found that reports 5 steps + sequential guidance + VAE slicing + int8 with a memory table [lit-15]; MuseTalk's own 30 fps on V100 claim, arXiv 2410.10122 (v3 retitled "Real-Time High-Fidelity Video Dubbing via Spatio-Temporal Sampling") [snippet]; LatentSync arXiv 2412.09262 [snippet].
- Novel vs not: each ingredient is generic; value is an honest table. Quality parity currently unproven.
- Minimum: 4 faces, SyncNet + a mouth-crop quality score + paired human check of cheap vs original, repeat runs for GPU noise, CPU/GPU thermal logging.
- Venues: CVPR 2026 had Efficient Deep Learning for CV, Embedded Vision and EDGE workshops [snippet]; 2027 editions unconfirmed. Also arXiv, GitHub. Odds: workshop ~35% if they exist; low novelty weight.
- Attack: "Engineering log, not science; GPU will be obsolete." Mitigation: frame as reproducibility with released scripts.

### F4. Negative results and shortcuts
- Claim: five plausible fixes fail or mislead (chin-crop fine-tune shortcut, sync-judge fine-tune blurs, real-mouth retrieval twitches, reference frame does not decide closure, sharpness metric gameable).
- Closest prior: shortcut learning in LatentSync [snippet]; crop leakage in HighSync [lit-15]; retrieval line from Video Rewrite 1997 to retrieve-warp-refine arXiv 2309.00030 [lit-15]. Mostly confirmations.
- Novel: documenting them with controls on a small model. Weak as a stand-alone: most are one face, one rater, and P12 is threshold-dependent.
- Venues: TMLR (accepts "modest" contributions if claims are supported) [snippet]; negative-result workshops: whether "I Can't Believe It's Not Better" runs in 2026-27 I could not verify. Odds: stand-alone ~15%; as a section of F2 it helps.
- Attack: "n = 1 everything."

### F5. Viewer-centred evaluation (phone size, platform compression)
- Claim: after platform re-encoding and at phone size, raters do not notice X but do notice Y.
- Closest prior: none found combining lip-sync generation, compression and phone viewing; adjacent: user studies with 10-25 raters on MOS or pairwise [snippet]; THEval's 3,519 ratings [snippet]. Our E5 notes: blur survives compression, seams vanish, flicker is the risk [lit-15].
- Novel: high potential, because no one has it. Minimum: 30+ raters on phones, 3 re-encode recipes, 4 faces, platform-specific uploads. That needs a crowd; EUR 0 and 5 volunteers cannot supply it.
- Venues: ACM MM-type human-factors tracks; QoMEX-type quality-of-experience venues (existence in 2027 not checked). Odds: low (~10%) with our rater pool.
- Attack: "Raters are friends, not representative; viewing conditions uncontrolled."

## 3. Ranked recommendation

1. **F2 as the paper, with F1 (offset calibration, SyncNet-vs-human) as its measurement section and F4 as an appendix of controlled negatives.** Reason: it is where our strongest replicated number lives, it answers a question practitioners actually have (the MuseTalk community pastes with default settings), the human test is the missing piece and is cheap, and a narrow honest claim can be fully supported.
2. F3 as a companion code/documentation release, not a paper by itself.
3. F1 alone; 4. F4 alone; 5. F5 (park until a rater pool exists).

**Target**: TMLR first (rolling, criterion is "claims supported by evidence", novelty not required, modest contributions accepted) [snippet]. KeySync reportedly appeared there [snippet, from a bibtex entry]. Side benefit: a TMLR-accepted paper could later enter the NeurIPS MLRC reproducibility track, which in 2026 required prior TMLR acceptance [snippet]; 2027 rules unknown. Interspeech 2027 (reported deadline 9 Feb 2027, secondary source; 4+2 pages; double-blind, preprint posting discouraged during review) is a poor fit for visual work and clashes with public LinkedIn posts. ICASSP 2027 deadline passed (Sept 2026).

### Six-week laptop-only plan (week 0 = this week: freeze claims)
- **W0**: fix report wording (audit items), commit pre-registration BEFORE any run (the audit showed our commit order did not prove it).
- **W1**: finish P16/P14/P15 (already queued). Get 3 more faces (needs owner OK to download: Wikitongues Spanish CC BY-SA/BY-NC, HDTF CC BY 4.0 [lit-15]) or consenting volunteers. Pre-register endpoints: primary = paired pairwise preference under dubbed audio; secondary = LSE-C difference, offset, jaw-motion proxy. **Kill/downgrade**: fewer than 3 faces by end of W1 means no paper; publish a blog/arXiv note with F2 as "single-face pilot".
- **W2**: generate 480 clips unattended (one GPU job at a time, guard at 87 C), plus two repeat runs for a noise floor. **Kill**: if the sync cost vanishes on the new faces, retitle as "face-dependent" and keep going; if the arms are visibly broken on >10% clips, fix the pipeline first.
- **W3**: offset calibration with shifted audio; build the blind, side-randomised rater sheets; pilot with 2 raters; fix wording.
- **W4**: collect ratings from 8+ raters, about 40 pairs each (about 12 min). **Kill/downgrade**: fewer than 5 raters finishing means "pilot", workshop or arXiv only.
- **W5**: analysis (clip- and rater-clustered bootstrap, report all arms and drops); draft; package code, clip list, licences.
- **W6**: independent audit (as E6), fix, post arXiv + submit to TMLR; then LinkedIn posts that match the paper's wording exactly.

## 4. Honest assessment

About **one third** of the way to a defensible TMLR-level empirical paper, and **roughly 10-15%** of the way to a main-conference paper [inference]. Infrastructure, controls and audit discipline are ahead of most small projects; the evidence base (one face, one rater, one dubbed clip) is far behind. The headline win (tight paste) is currently a sync-costly, original-speech-only observation.

Three cheapest credibility gains:
1. **Four real faces, two Spanish, from open footage** (removes the biggest reviewer objection and unlocks the 4-face rule).
2. **Eight or more raters on dubbed (new-speech) pairs, blinded and pre-registered** (answers "does it look better when it matters").
3. **Public release with licences and a timestamped pre-registration** (code, clip IDs, scoring scripts, CSVs; footage licences CC BY-SA recorded; MuseTalk/LatentSync weight terms noted; move P1-P13 into the ledger). Also add the missing noise-floor runs.

## 5. Claims we may state publicly today (safe wording)

- "On one presenter's footage, MuseTalk 1.5 with a tight mouth-only paste loses about 0.8-1.3 SyncNet confidence points versus its default paste (36 of 36 sentences); wider masks lose less."
- "In my own side-by-side looks at a few pairs on original speech, the tight paste showed less smearing around the mouth. One viewer, not a study."
- "SyncNet measures a constant +1 frame (40 ms) offset on MuseTalk output of this presenter (119 of 120 clips); real speakers measure 0. Not yet checked on other faces or with a second estimator."
- "A chin-based crop can let a fine-tuned model read the mouth opening from the crop; a wrong-audio control exposes it. (Known mechanism; our instance.)"
- "With step reduction, 8-bit weights and VAE slicing, LatentSync 1.5 peaked at about 2.2 GB instead of 6.7 GB on a 10-sentence test with similar SyncNet scores; no human check yet."
- "MuseTalk 1.5 ran a 10 s 1080p clip in 240 s on an RTX 2080 Super, 17 s of it in the neural core." (one run)
- "Several of my own metrics gave wrong answers (sharpness, mouth-follows, an early closure claim); I list the withdrawn claims."

**Do not claim**
- A new method, a new mask, "mask-free", leak-free sync, or "keeps sync" for the tight paste.
- "Preferred in blind side-by-sides" without "one rater, few pairs, original speech".
- Any Spanish-vs-English closure gap; "script wording does not matter"; "two faces / replicated".
- "7x cheaper", "same quality" for the cheap LatentSync setup, or fusing the LatentSync memory result with the MuseTalk paste result in one sentence.
- That real-mouth retrieval is better, or that it is why the crispness appears.
- That MuseTalk "cannot close lips" in general (silent-clip result is one clip; closure metric not validated).
- Anything about FlashLips or Lip Forcing performance on our hardware (not run; not runnable).

## 6. What I could not verify
- I opened no external page; every external fact above is a search-result summary [snippet] or from our earlier literature review. arXiv numbers and titles were returned by search for 2410.10122, 2412.09262, 2505.00497, 2603.03882, 2511.04520, 2405.04327, 2403.06421, 2610.23558; titles of others (2507.20452, 2512.21736, 2309.00030) come from [lit-15].
- UniSync's venue (only v1 preprint seen); LiveSync's detail (only conclusion seen); KeySync's TMLR acceptance (bibtex snippet only).
- That no one has reported a +1 frame SyncNet offset (searches found none; absence is weak).
- Interspeech 2027 dates (secondary site and conflicting "TBA" listing); official ACM MM 2027 call; CVPR 2027 workshop list (proposal notifications were due 22 Dec 2026, so the list does not exist yet); whether ECV/EVW/EDGE or any talking-head workshop recurs; whether a negative-results workshop exists in 2026-27; SIGGRAPH Asia 2026 posters, QoMEX, and ICASSP/ICIP 2028 dates (not searched).
- The acceptance odds are my guesses, not data.
