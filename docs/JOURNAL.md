# Research journal (plain language)

The running story of the project, kept so it can become a paper. Newest entries go at the bottom of the timeline.
Full numbers: `research/07-overnight-results.md` and `../results/ledger.csv`.

## The question
Can a talking-head video (a real clip whose mouth is redrawn to match new audio) look convincing when made on cheap hardware: a laptop now, a phone later? Why do small models fail at the mouth, and can that be fixed?

## Words used here
- **Model**: the program that draws the new mouth. **MuseTalk** and **LatentSync** are two free ones.
- **Steps**: how many times LatentSync refines the picture. More steps = slower. MuseTalk does it in one.
- **Guidance**: how hard the model is pushed to follow the audio.
- **Sync score**: an automatic judge (SyncNet) of whether lips and sound match. A stand-in for a human, not a human.
- **Lip closing**: whether lips actually shut on B, P and M.
- **8-bit**: storing the model's numbers more roughly so it takes less memory.
- **Fine-tuning**: training an existing model further on our own examples.
- **Weights**: the trained numbers that make up a model. Without them a published method cannot be run.

## Timeline
| Date (2026) | What we did | What we learned |
|---|---|---|
| 12-15 | Plan; MuseTalk on the laptop; 10 test sentences (5 English, 5 Spanish) | It runs on 8 GB. Video and identity look fine, lips do not |
| 12-16 | Compared with real speakers | Real lips close much more than MuseTalk's. Real human voices do not fix it, so it is the model |
| 12-16 | LatentSync 1.5 on the same sentences | Better on automatic scores, slower |
| 12-16 night | Made LatentSync cheaper | 5 steps scores like 20; 8-bit scores like full; 2-3 GB of memory |
| 12-16 night | Fixed how the face is pasted back and saved | Eyes and forehead much sharper |
| 12-16 night | LatentSync 1.6 (draws a bigger mouth) | Hardly better, about 2x slower |
| 12-16 night | CPU only (no graphics card) | About 13 minutes per 3-second clip |
| 12-16 | Human review of side-by-side clips | See below. Automatic scores missed the teeth problem |

## Human judgement (the one that counts)
One rater (project owner), not blind.
- Before the overnight run: every MuseTalk clip below 5/10 because of the lips.
- MuseTalk, first review clip: 5/10. Looks "pretty okay"; some skin paler than it should be; lips do not follow the audio well enough.
- LatentSync 1.5 and 1.6: first view worse than MuseTalk because of strange teeth; second view "not that bad", lips partly aligned, teeth still stand out. 1.5 and 1.6 look alike.
- The computer voice does not sound real.

## Findings worth a paper (so far)
1. Automatic scores and the human eye disagree: scores preferred LatentSync, the eye noticed teeth that no score measures.
2. Much of the blur came from the surrounding code (paste-back and saving), not the model.
3. A 20-step model gives the same scores with 5 steps.

## Corrections (claims we withdrew or must limit)
- "Spanish closes lips far less than English": came from a flawed measure. Withdrawn.
- "Small models barely move the lips": not supported after comparing with real speakers. Withdrawn.
- "Cheap setup has the same quality": true for the automatic scores only. Teeth were not measured and no human compared cheap against original.
- "Guidance 2.0 is best": by scores. In stills, stronger guidance gives harsher teeth and mouth.

## Not done yet (needed before any paper)
- Blind ratings by several people.
- More than one face (everything so far is one stock clip, test only).
- A score that notices bad teeth.
- Testing the ideas from recent papers (FlashLips and others). **Not tested**: we found no downloadable code or weights. Their claims are unverified.
- Licences of the models and of the footage.

## Planning (open, nothing launched)
Options:
- **A. Fine-tune MuseTalk.** Start from the one you liked most. Unknown: whether its training fits in 8 GB.
- **B. Own two-part system for one person.** Part 1 turns audio into mouth shape; part 2 draws only the mouth, learned from that person's real footage, so the teeth are theirs and not invented. Most interesting, most risk.
- **C. Polish only** (colour match, soften teeth). Quick, little research value.

Proposed: B as the research question, A as the thing to beat.
Proposed success bar: 7/10 average on lips, 5 volunteers, blind.
Open: can we get about 10 minutes of video of a consenting person speaking English and Spanish?

## Decision (2026-12-16): option A, train MuseTalk further on one person
- Footage: Steve Kaufmann, 13 minutes, several languages including English and Spanish (Wikitongues, Wikimedia Commons, CC BY-SA 4.0). Source details in `ai-video-work/testset/train_raw/steve_source.json`. Research only: clips with words he did not say stay private.
- MuseTalk's official training needs about 32 GB+ of graphics memory (its README); we have 8. Plan: train only a small add-on (LoRA), one picture at a time. Not yet tried.
- Test plan (proposed, waiting for go-ahead): (1) keep some English and Spanish speech aside, never trained on; (2) run MuseTalk as it is on that speech with his real voice; (3) train the add-on on the rest; (4) run again; (5) rate blind, real video vs before vs after.
- Stop rule: if "after" does not look clearly better than "before" to the human rater, drop A.

## Fine-tune test: rules fixed before training (2026-12-16)
- Go-ahead given by the project owner.
- Never trained on: 0:20-0:35 (English speech), 3:20-3:35 (Spanish speech), 0:48-1:03 and 3:48-4:03 (the footage whose mouth gets redrawn). Code: `harness/finetune/split.py`.
- Automatic test, on the held-out speech: the model sees his real frame with the mouth hidden, a reference picture from another moment, and the audio. We check (a) does the drawn mouth open and close when his does, (b) does it close when he closes, (c) how close the lower face looks to the real one, (d) sharpness.
- Two controls: the best this pipeline could ever produce, and the same model fed the wrong audio (a model that really listens must score clearly worse then).
- What counts as better: (a) and (c) both improve on the untrained model in both languages, and the human rater agrees on the side-by-side clips. Scores alone do not count.

## Fine-tune run 1: result (2026-12-16)
4,000 steps of the small add-on plus the last layers, on the 8 GB laptop. About 3.5 hours, including restarts. Numbers: `results/finetune_run1_paired.csv` and `results/finetune_run1_dubbed.json`.

**Paired test (held-out speech, mouth hidden, his own frames)**, untrained -> trained, English / Spanish:
| | untrained | trained | best possible |
|---|---|---|---|
| Mouth follows his real mouth | 0.63 / 0.61 | 0.82 / 0.82 | 0.99 |
| Lower-face error (lower is better) | 19.3 / 18.3 | 9.0 / 9.2 | 3.6 / 4.8 |
| Amount of mouth movement vs real | 0.94 / 1.02 | 0.74 / 0.56 | 1.00 |

**It was misleading.** With the wrong audio the trained model still followed the mouth (0.30 / 0.19; untrained about 0).

**Cause found:** MuseTalk cuts the face crop down to the chin, so an open mouth makes a taller crop. The crop's shape alone predicts mouth opening (0.62 English, 0.34 Spanish), with no audio. Fine-tuning learned to read it.

**Real dubbing (new audio on other footage, one 15 s clip per language):**
| | untrained | trained |
|---|---|---|
| Follows the new speech | 0.69 / 0.67 | 0.50 / 0.59 |
| Copies the original footage | 0.15 / 0.04 | 0.52 / 0.46 |

**Verdict: run 1 made dubbing worse.** By the rules fixed beforehand it does not count as better. The trained face may look more like him, but no human has rated the clips yet (`review/finetune_en.mp4`, `finetune_es.mp4`). In sampled frames its teeth look like a pale smudge.

**What this teaches (possible paper material):**
1. A test that hides the mouth of the same frame can be fooled by the shape of the crop. Always add a wrong-audio control and a dubbing test.
2. Fine-tuning MuseTalk on one person with its own crop can teach it to copy the footage.
3. Unchecked: whether others have reported this crop shortcut. Search before claiming it as new.
"Closes when he closes" (97%) is also unreliable here: a mouth that barely moves passes it.

## Next (not started; waiting for the owner)
1. Retrain with a crop that ignores the chin (written, not yet run: `harness/finetune/chinfree.py`, `rebox.py`, `dub.py`).
2. Owner's idea: train mouth-first, then the whole lower face, and compare with the usual mix. Only after step 1.
3. Owner is reading the papers first.

## Human judgement on fine-tune run 1 (owner, not blind)
- Watched the real / before / after clips: the chin and the areas around the face clearly lack the detail of the real video. Acceptable for social media, where it would not be noticed.
- No before-versus-after preference on the lips stated yet.
- Render time measured: 6 to 7.5 minutes per 15-second clip on the laptop.

## Owner's review and reading (2026-12-17)
- Lips: no interesting difference between before and after. The trained version looks more smudged around the mouth.
- The three goals, in the owner's words: (1) lips in sync with the audio, (2) the right mouth movements, (3) no loss of the real video's detail around the mouth. All on small computing power. Speed matters less.
- Automatic scores disagreed with the owner's own look at the videos.
- The crop-size test (`harness/eval/musetalk_crops.py`) was started and stopped by the owner. No results.

## Correction: the shortcut is already known
LatentSync's paper (arXiv 2412.09262, section 1) reports that lip-sync models guess the mouth from visual cues and ignore the audio. It also avoids landmark-based masks because their movement reveals the lips (section 3.1). So the general finding is **not ours**. What we saw is one instance: MuseTalk's chin-based crop, exploited by one-person fine-tuning. Whether that instance is reported elsewhere is unchecked.

## Why run 1 may have smudged the mouth (likely, untested)
We trained with average-difference and perceptual losses only. We skipped the lip-sync judge (SyncNet) and the sharpness stage that the model's authors use. So run 1 tests our recipe, not fine-tuning in general.

## Round 2: plan and pass rules (2026-12-17, written before running)
Owner's go-ahead: try everything, one by one, report at the end. Baseline is untrained MuseTalk dubbing: follows the new speech 0.69 / 0.67, copies the old footage 0.15 / 0.04 (English / Spanish, 15 s each).

| # | Experiment | Counts as promising if |
|---|---|---|
| E1 | Crop and paste variants, no training | more mouth/chin detail than standard without following the speech worse |
| E2 | Audio-only model predicts mouth opening | matches his real mouth better than MuseTalk does on held-out speech (above 0.63 / 0.61) |
| E3 | Fine-tune with the chin-free crop | in dubbing, follows the new speech better than untrained and copies the footage no more |
| E4 | Fine-tune with the lip-sync judge (only if it fits in 8 GB) | same rule as E3 |
| E5 | Mouth-first training order (owner's idea) | beats E3 on the same rule |

Every dubbing result is scored the same way. A score alone does not count: the owner's eye decides.

### E1 result: crop and paste variants (untrained model) - not promising
Follows new speech (English / Spanish): standard 0.69 / 0.67, mouth-only paste 0.67 / 0.65, crop at 85% 0.60 / 0.58, crop at 70% 0.34 / 0.36. Copies old footage rises from 0.15 / 0.04 to 0.55 / 0.49 at 70%. Tight crops also produce a visible double chin in sampled frames. The higher chin "detail" at tight crops is original footage left in place, not a better drawing. Mouth detail did not improve (about 0.1-0.2 of the real footage in every variant). Likely cause, untested: the model was trained on one framing and breaks outside it. Numbers: `results/e1_crops.json`.

### E2 result: audio-only mouth opening - passes its rule
A tiny model (0.19M weights) that never sees the face predicts how open his mouth is from the audio. Held-out speech, same frames and same "truth" for both: audio-only **0.72 / 0.70**, untrained MuseTalk 0.63 / 0.61, plain loudness 0.08 / 0.03 (English / Spanish). So the audio holds more mouth information than MuseTalk uses. Limits: the tiny model learned from his own footage and MuseTalk did not; this measures opening only, not lip shape or teeth.
Check on the lip-sync judge before E4: on held-out speech it picks right audio over wrong audio 76% of the time (chance 50%). Good enough to train with, too weak to grade with.

## Correction: the "7x cheaper" figure (2026-12-17, found while writing the web report)
The earlier "about 7x less GPU work" compared 20 passes at guidance 1.5 with 5 passes at guidance 1.0, and guidance 1.0 loses quality. Supported: 4x fewer passes at equal scores (guidance 1.5). Public write-up: `docs/website/research-report.md`.

## Ideas raised 2026-12-18 (owner's brainstorm; nothing launched)
Owner's observation: recent papers separate or mask the mouth and generate it on its own. Owner's product idea: shape the script so the model meets fewer hard sounds.
Levers listed, all untested: (1) mouth-difficulty of the script (few B/P/M/F/V and rounded vowels) - rank sentences by our closure measure, compare easy vs hard sets; (2) edit around weak spots: face on screen only for easy lines, cutaways over hard words; (3) shot size: the model draws 256 px, so a smaller face on screen hides blur; (4) choose the reference picture per sentence (the reference mouth shape leaks into the output, measured earlier); (5) a recording checklist for the speaker (calm, face large, bright); (6) slower speech rate; (7) real voice for the on-camera lines; (8) two-part system: audio -> mouth shape, then a mouth-only drawing built from his real footage (E2 is the first half); (9) spend compute only on chunks with B/P/M, best-of-N takes.
Spanish: no dedicated open Spanish lip-sync model found in one search. MuseTalk's README lists Chinese, English, Japanese. Our own measures show the closing defect is the same in both languages, so "needs a Spanish model" is not shown. Spanish video data: LIP-RTVE and CMU-MOSEAS (about 13 h each, access terms unchecked), MultiTalk (20 languages, non-commercial, Spanish not confirmed).

### Scope note (2026-12-18): narrow or broad is decided by results
Owner does not want to focus only on real estate (physiotherapists and other small businesses too). Plan: real estate is the test bench. Add a second script set in a physio style (free-form, 8-10 s, medical words) and run every lever on both sets. Levers that do not depend on the business: mouth restorer, mouth-zoom retrain, taste model, designed recording, cut rhythm, timing offset. Levers that depend on repeated scripts: templates and word bank, script linter, Spanish dialect wording, short exposure. Decision rule (written before running): template levers help real estate but not physio -> narrow wedge on repetitive-script businesses; the business-independent levers lift both -> broad.

## Round 2 results (run overnight 2026-12-18; all numbers measured, one person's footage, one run each)
Run order and scripts: `harness/overnight/`. A temperature guard froze each job at 87 C and resumed it after cooling. Numbers are in `results/round2/`.

### Paired test (held-out speech, 750 frames; mouth hidden, model redraws it)
| Model | Follows real mouth | With wrong audio | Mouth opens (share of real range) | Mouth sharpness vs real |
|---|---|---|---|---|
| Untrained | 0.67 | -0.01 | 0.93 | 0.31 |
| E3 chin-free, 4000 steps | 0.77 | 0.03 | 0.63 | 0.37 |
| E5 mouth-first | 0.77 | 0.00 | 0.59 | 0.37 |
| E4 with lip-sync judge | 0.73 | 0.03 | 0.72 | 0.31 |
The shortcut from run 1 is gone: with the wrong audio all three fall to about zero (run 1 stayed at 0.30 / 0.19). The "closes when the real mouth closes" column (0.94-0.97) is not trusted: the trained models open less overall, so they close easily, and with wrong audio the same column is about 0.5.

### Dubbing test (new speech over other footage; mean of the four pairings)
| Model | Follows new speech | Copies old footage | Mouth opening vs real | Mouth detail | 
|---|---|---|---|---|
| Untrained, MuseTalk crop | 0.694 | 0.024 | 0.96 | 0.149 |
| Untrained, chin-free crop | 0.694 | -0.016 | 0.93 | 0.140 |
| E3 chin-free fine-tune | 0.718 | 0.078 | 0.89 | 0.109 |
| E5 mouth-first | 0.733 | 0.072 | 0.88 | 0.106 |
| E4 judge (batch 2, 6000 steps) | 0.762 | 0.051 | 0.96 | 0.093 |
Verdicts against the rules written before running:
- **E3: marginal, not a clean pass.** Follows the speech slightly better (+0.02), copies the footage slightly more (0.08 against 0.02), mouth is blurrier. Avoids run 1's failure (copying 0.5).
- **E5: no real difference from E3** (+0.015 follows, copying the same). Mouth-first order did not help on these numbers.
- **E4: the best at following the speech (+0.07) and the only one that keeps the mouth opening at real size.** Copying is a little above untrained (0.05 against 0.02) and its mouth detail is the lowest of all. So the lip-sync judge fixes timing and movement but not the blur. Caveats: it ran at batch 2 and 6000 steps (batch 4 needs 8.3 GB and spilled into system memory at 13.7 s per step, over 14x slower), so it is not a like-for-like comparison with E3 and E5.
- Across all models, Spanish speech is followed better than English speech in this test (E4: 0.81 against 0.72). Not explained.
The owner's eye decides: blind side-by-side clips in `ai-video-work\review\sbs` (key in KEY_private.csv).

### Physio-style sentences through untouched MuseTalk (12 clips)
Closure depth (lower = lips close more) ranges from 0.48 to 1.04 between sentences, with 5-20 bilabial letters per clip. Normal-speed means: English 0.75, Spanish 0.77. Speech 20% slower: no consistent effect (two clips better, one worse, one unchanged). The spread between sentences is as large as any effect, so this test cannot say whether script difficulty matters. Needs many more sentences per condition. `results/round2/physio_musetalk_untouched.csv`.

### Audio-only learning curve (3 random draws per size, held-out English / Spanish)
1 min of footage: 0.55 / 0.54. 2 min: 0.66 / 0.65. 4 min: 0.66 / 0.65. 8 min: 0.75 / 0.71. All (about 10 min): 0.75 / 0.70. It levels off near 8 minutes. 2 minutes already matches untrained MuseTalk (0.63 / 0.61). Still one person, opening only, not shape or teeth.

### Not run, and mistakes made on the way
- Not run: reference-picture choice, shot size, personal mouth restorer, mouth-zoom retrain, taste model. The timing-offset clips were made for the owner's eye only (`ai-video-work\review\offset`, key private), no scores.
- Mistakes (fixed, cost time only): Git Bash path style broke the dubbing arguments; a loop swallowed its own input; a Chinese character crashed the MuseTalk log; the judge loader missed the MuseTalk import path. None changed a result.

### Owner's eye on round 2 (2026-12-18, first clip only: English)
In the blind English side-by-side the owner picked version 1 as the best lips. Key: version 1 was the **untrained** MuseTalk (chin-free crop). So by eye none of the fine-tuned versions (E3, E5, E4) beat the untrained model, whatever the scores said. The owner's reading of E4: the judge helps timing but the model "does little fixings" and the mouth blurs; wants one good pass instead. Spanish clip and timing clips not yet judged. Owner also corrected the framing: levers must cover real estate and other businesses, not only physio. Open: the script-lever test (physio set) was not a proper test of "easy script vs hard script" - see the plan below if run again: matched easy/hard sentence sets (about 30 each), several voices, face footage without the 6-second loop jump.

## 2026-12-18 (round 3): owner's first look at the real-mouth clips
- Owner watched the 12 P5 comparison clips: the mouth area flickered ("hyper speed") in all of them, so no verdict. Remark: where the difference was visible, the version with real detail added looked better than the one without. My mistake: those clips used a different random reference picture for each frame. Fixed in P6 (one reference per clip). Lesson recorded: always compare a clip's frame-to-frame change with the real footage before showing it.

## 2026-12-18 (round 3): P6 sequence-aware real-mouth retrieval, numbers (one person, one run, owner's eye pending)
Same 750 held-out frames, one fixed reference per clip. Donor changes per second: nearest-frame 19.7, sequence-aware 1.5 (92.6% fewer, 95% range 91-94% over 30 one-second blocks). Mouth-area flicker relative to real footage: nearest 1.41, sequence 1.08, plain MuseTalk 0.69. Mouth follows speech: plain 0.65, nearest 0.63, sequence 0.66. Wrong audio: about 0.05 for all arms (no leak). Sharpness score about 0.65 for both real-mouth arms vs 0.32 plain, but plain sharpening scores 1.36, so sharpness is not evidence. Owner's blind verdict (12 pairs: 8 sequence-vs-nearest, 4 sequence-vs-plain, sides balanced) pending. Settings: cut cost 0.65 fixed beforehand; seqB (2.0) lowered mouth_corr to 0.59, so not preferred. Ops lesson: two GPU jobs plus manual process-suspension wedged the card (100% load while both frozen); now run one GPU job at a time. bench.py can now resume (skips finished clips).

## 2026-12-18 (round 3): owner's eye on P6 (redone clips)
Owner: no more fast-frame problem. Real-mouth detail (both nearest-frame and sequence-aware) looks slightly more detailed and realistic, but "one lip goes over the other lip", things twitch, so "you automatically know it's AI": not above the basic quality threshold. Plain MuseTalk: stable, slightly soft around the mouth, judged acceptable for TikTok/Instagram-length clips; detail is still preferred. Pairs 9-12 (sequence vs plain): mixed (about 2 of 4 for sequence, one answer unclear), pass rule (3 of 4) not met. **P6 verdict: fails the owner's eye** despite passing its numbers (92% fewer donor changes). Lesson: lower jump count and flicker score are not enough; borrowed detail still doubles lip edges because the donor's lip shape differs from the generated one, and the remaining 1.5 donor switches per second are visible. Possible fixes (untried): detail only inside the teeth/inner-mouth region with zero effect at lip edges (P7), hold one donor much longer, smooth the borrowed detail over time. Next, cheaper control first: mild, time-smoothed sharpening of MuseTalk's own mouth.

## 2026-12-18 (round 3): owner's eye on mild sharpening of MuseTalk's own mouth (10 of 12 pairs judged; owner tired)
Sharpened-only (pairs 1-6): sharpened better in 3 (one marginal), ties 3, plain better 0. Sharpened + 3-frame time smoothing (pairs 7-12, only 7-10 judged): smoothed better in 3 (one weak), tie 1, plain better 0. Never worse than plain, no flicker, no doubled lips, but owner: "relatively tight... not a big enough change". Verdict: safe small gain, not the step change we want. Owner's idea: stop the generated mouth from competing with the real one (replace, not add). Next test: full replacement of the mouth by a sequence-chosen real mouth (colour-matched, union mask so no generated lip peeks out).
- Owner, after the sharpening clips: teeth "didn't look that fake", maybe slightly chopped; this is "a cheap baseline" he preferred. **Standing baseline for round 3: mild, time-smoothed sharpening of MuseTalk's own mouth (strength 0.7, 3-frame detail average).** Fancier methods must beat it by eye.

## 2026-12-18 (round 3): P7a replace-the-mouth (numbers; owner's eye pending)
Real mouth (chosen as a sequence) replaces the generated one inside a union mask with colour matching, instead of adding detail on top. Same 750 held-out frames, one fixed reference. Flicker vs real: plain 0.67, sharpened 0.79, replace(cost 0.65) 1.01, replace(cost 1.5) 1.00. Mouth follows speech: plain 0.65, sharpened 0.65, replace 0.59, replace(1.5) 0.44 (longer holds cost accuracy). Donor changes per second 1.5 / 0.8. My own look at frames: much crisper lips and teeth than plain, no doubled lips; teeth lean slightly gray-blue in some frames (colour match used the average over lips and skin). Wrong-audio check not yet run for this arm. 10 blind pairs sent (6 vs plain, 4 vs the sharpened baseline). Pass rule set now: preferred over the sharpened baseline in at least 3 of 4 pairs and over plain in at least 5 of 6, with no twitching or doubled lips reported.

## 2026-12-18 (round 3): P1 script lever result (this presenter's footage, untouched MuseTalk, 212 clips, one run)
Settings as in the protocol (T_fail 0.611, fixed pooled denominator per language, isolated events only). English 28 pairs, Spanish 25 pairs (under 30, so weak). Isolated closure events per second: easy 0.08 (EN) / 0.12 (ES), hard 1.05 / 1.15. **Failed closures per second: easy 0.007 / 0.012, hard 0.051 / 0.074.** Hard minus easy 0.044 (95% range 0.019 to 0.071) in English, 0.062 (0.019 to 0.106) in Spanish. Pre-set rule: worth using needs at least 0.5 with the range above 0.2; **the whole range is below 0.2, so verdict: no useful effect** on this presenter. Why: closures rarely fail at all here. Share of isolated closure sounds that fail: hard 4.8% (EN) / 6.5% (ES), easy 9-10% on very few events (real speakers are 10% by construction of the threshold). Mean normalised depth about 0.40 for both, close to real speakers' median 0.33. So on this presenter's footage MuseTalk closes lips about as often as real speakers; one failed closure per roughly 14-20 seconds of hard script. The earlier "closure problem" (depth 0.75, stock face) was largely a property of that other, more expressive face. Owner's blind easy/hard eye check not run (no measurable effect to confirm). Limits: one face, one run, weak pair count, depth threshold from 44 real events.

## 2026-12-18 (round 3): owner's eye on P7a (replace the generated mouth with a real one)
Owner: much crisper than plain MuseTalk, "I don't even need to say left or right"; teeth "very, very good". Problems: a halo of diffusion around the mouth (the mask was too wide and sat on MuseTalk's soft crop), and the mouth twitches and changes shape between frames, so it "loses the realism"; follows the speech "much, much worse" than the 0.59 number suggested. Owner's idea: the system misses context between frames; the mask should cover as little as possible but must adapt per frame. Verdict: first clear visual gain over the baseline; not yet realistic. Led to P7b (tight mask on the real frame, smoother donor choice, cross-fade, shape-jerk metric) and P7c (longer window, lip-corner feature).

## 2026-12-18 (round 3): P7c longer context (negative)
11-frame window plus lip-corner height for choosing the real mouth. Mouth follows real 0.549 (P7b r3 0.633, plain 0.650), contour jerk 0.926, donor changes 1.13 per second (r3 1.87), wrong audio 0.14. Fewer jumps but worse following; no gain over r3, so not shown to owner. Results in results/round3/p7c_scores.csv.

## 2026-12-18 (round 3): owner's eye on P7b (tight paste on the real frame) and P7c
Owner on P7b: for most clips clearly better than plain MuseTalk, "impressive improvement". Remaining issues: (1) in pairs 1-2 the mouth looked angled in an odd way and part of the lower-left teeth disappeared (looks like a bad start position; my reading: the borrowed mouth is scaled and moved but never rotated to the head tilt); (2) the overlay edge over the skin and wrinkles feels artificial (patch of donor skin, paler patch under nose in my frame check); (3) lip quality good. Idea from owner: keep MuseTalk but with our tighter paste (so less diffusion) = test MuseTalk's own mouth pasted tight on the real frame. Owner on the 2 P7c clips he asked to see: the overlap still feels artificial, lips good, lips may not move enough to follow the speech (consistent with P7c mouth_corr 0.549). Next: P7d (rotation-aware warp, tight union mask, seamless blend option, teeth colour pull, own-mouth control), plus an amplitude check (opening range vs real).

## 2026-12-18 (round 3): P7d numbers (owner's eye pending)
Rotation-aware warp, tight union mask (generated + donor + real mouth outlines), colour pull toward generated mouth, r6 = seamless blend, base_tight = MuseTalk's own mouth pasted by the same mask (control for owner's idea). Mouth follows real: plain 0.650, base_tight 0.730, r3 0.633, r5 0.627, r6 0.672. Flicker vs real r5 0.95, r6 1.15 (r6 not sent). Contour jerk r5 0.93. Wrong audio r5 0.174: fails the 0.15 rule set beforehand (r3 0.10): the mask outline now follows the real mouth. Disclosed; the visible effect is not yet known. Sent 3 pairs sharp vs r5 and 3 pairs base_tight vs r5. Metric caveat: base_tight scores above plain on mouth-follows though the mouth is identical, so crispness helps the landmark finder.

## 2026-12-18 (round 3): P2 step 1, SyncNet timing offset on 120 P1 clips (untouched MuseTalk, this presenter)
SyncNet's best offset was +1 frame (40 ms) on 119 of 120 clips (0 on one); median 1 in both languages, cluster bootstrap range [1, 1]. Pre-set rule met: a constant offset exists (median not 0, range excludes 0). Comparisons: real speakers (5 clips) read 0; the earlier stock-face MuseTalk clips read -2 frames (opposite sign). So the offset is not one fixed lag of the model; it depends on the face/footage. A one-frame (40 ms) shift is near the limit of what people notice. Step 2 (owner blind 3-way pick, audio shifted by -40, 0, +40 ms, 12 trials) not run: it costs the owner 36 short clips for a lever that is probably small; I will offer it later. SyncNet confidence barely changes with a pure shift, and SyncNet is biased toward certain models, so this is a pointer, not proof.

## 2026-12-18 (round 3): owner's eye on P7d (6 clips: videos 1-3 sharpened baseline vs r5; videos 4-6 MuseTalk's own mouth on the real frame vs r5)
Video 1 (r5 right): "so good": hardly any diffusion over the face, proper mouth, follows the sound; "massive improvement". Video 2: quality good, teeth normal, but the movement over the overlap does not feel natural. Video 3: similar to 2; by quality r5 wins, for a plain social-media clip he would pick the baseline. Video 4: very odd teeth placement and movement (teeth seem to stay put while the mouth moves), no flow with the sound, "horrible". Video 5: cannot tell the two arms apart. Video 6: distinguishes them clearly; good; one small odd mouth movement on an intonation. Overall: "first and last clip good". Insight he drew: in 4 and 5 the two arms looked the same, so most of the gain may come from the small tight paste (diffusion limited to the mouth), not from the borrowed real mouth. His standard: even short social clips should not show diffusion that would not hold up over 30 seconds.
My reading and a caveat to disclose: (1) the "plain MuseTalk" arm in all my pairs is MuseTalk's raw 256 px crop, including soft eyes and forehead. MuseTalk's own paste-back (blend.py, jaw mask, lower 50 % of the face) already keeps the real upper face, so my pairs overstate the gain on the upper face; the lower face diffusion (cheeks, chin, wrinkles) is the real difference. (2) base_tight vs r5 is the key control: if they look the same, the donor library is not needed for the visible gain. P8 builds the fair control: official-like paste (lower half) vs tight paste vs tight plus mild sharpening, no donors.

## 2026-12-18 (round 3): owner's eye on P8 (MuseTalk's own mouth only, no borrowed mouth) = first clear win
Video 1 (official-like lower-face paste vs tight paste): the tight paste (right) "excellent", little diffusion, teeth look very special in movement. Video 2 (tight left): tight better, one extremely small glitch. Video 3 (tight vs tight plus sharpening): cannot tell, "insane". Video 4: moves properly; he sees slightly less diffusion over the mouth on the sharpened one (left), the other is also above the threshold. Owner's note: this person is a hard test case (many skin volumes and wrinkles; younger users with smoother faces would show less of the problem). Verdict: tight mouth-only paste beats MuseTalk's usual lower-face paste (2 of 2 clear, 4 clips); mild sharpening on top = no clear difference. **Headline: the recipe that works is MuseTalk's own mouth, confined to a small area, the rest of the frame kept from the real video. No real-mouth library needed.** Caveat: crop-level test on 256 px crops, one face, one rater; the full-size pipeline is next (P9 timing run).

## 2026-12-18 (evening): 5.5 s before/after clip with a male voice; repo pushed
Made a 5.5 s before/after clip (male voice en-GB-Ryan from the P1 set, same face): left MuseTalk as shipped, right tight mouth-only paste; frame check shows the cheeks and wrinkles kept on the right. Timing of this run was slower (277 s) because the GPU was throttled to about 645 MHz. Pushed the branch to GitHub (public repo) with `GIT_TERMINAL_PROMPT=0` and a timeout: it worked, no popup. Added `docs/README_FOR_AI.md` as the entry point for other AIs.

## 2026-12-18 (night): OPEN ISSUE, owner says the audio clearly does not follow the lips in the 5.5 s male-voice clip
Owner (after watching `review\before_after_5s_male_LABELED.mp4`): the audio is clearly not following the lips; parked for today, no action wanted. Not investigated. What I know: I checked only a still frame before sending and did NOT run SyncNet or any timing check on this clip (a gap in my own check-before-sending rule, which was written for flicker). Both arms (official paste and tight paste) come from the same generated mouth, so if the problem is real it is in the generation or the audio, not the paste. Candidates to check first next session: (1) whether the video and the audio muxed into the clip line up (SyncNet offset and confidence on `product_work\official5.mp4`, `tight5.mp4`, and the 10 s clips, against the known +1 frame on this presenter); (2) my `harness/product/tight_inference.py` frame cycling and chunk alignment against MuseTalk's own script (fps, padding 2/2, duplicated first/last frames); (3) this voice (en-GB-Ryan, TTS) and the speaking rate; (4) the 10 s blind clip (`full10_pair.mp4`) for the same symptom, since it uses the same script. Until then, do not use these clips as evidence of "follows the speech".

## 2026-12-21 - Sync check on the full-size clips (open issue, step 1)
SyncNet on official5/tight5/official10/tight10 (640 px copies). Offset +1 frame (40 ms) on all four, the same as every other MuseTalk clip: NO timing shift. But confidence (LSE-C, higher = better; real video ~7-9): official5 4.88, tight5 3.54, official10 6.32, tight10 4.65. LSE-D (lower = better): 9.37 / 10.14 / 8.41 / 9.38. So the tight paste costs about 1.3-1.7 confidence points vs the official paste on this clip, and the 5 s clip is weaker than the 10 s one. The source videos (v5, v10) have no audio track, so no real-footage baseline. Reading: the owner's "audio not following the lips" is probably weak/under-moving mouth, not a delay. The earlier crop-level P8 win did not measure sync, so the claim "tight paste keeps sync" is NOT established at full size. Data: results/round3/p10_sync_fullsize.csv. Next: amplitude check (mouth opening vs real), and the same SyncNet comparison on more clips.

## 2026-12-21 - Mouth amplitude on the full-size clips
Mouth opening (lip gap / mouth width, MediaPipe) on source (silent), official and tight clips; csv `results/round3/p10_amplitude_fullsize.csv`. 90th percentile of opening: 5 s clip source 0.222, official 0.203, tight 0.232; 10 s clip source 0.194, official 0.205, tight 0.232. So the tight mouth opens as wide as or wider than the official one: the "mouth under-moves" guess is NOT supported. What does stand out: fraction of frames with lips closed: 5 s clip official 0.7 %, tight 0.7 % (silent source 33 %); 10 s clip official 11.6 %, tight 10.0 % (source 27 %). In the 5 s clip the lips almost never close, with both pastes. That fits the owner's "audio does not follow the lips" (a mouth that stays slightly open while the speech has closures) and the earlier Spanish/English closure finding. Combined with the lower SyncNet confidence for tight (see above), the sync complaint is best explained by missing closures plus a small sync loss, not by delay or small amplitude. Next: closure check with the text of the 5 s clip (forced alignment), then closure vs mask size.

## 2026-12-21 - Fast pipeline, silent-audio test, literature review
- Fast pipeline `harness/product/tight_fast.py` (cache of landmarks/boxes/latents per video, paste only around the mouth, frames piped to ffmpeg): 5.5 s clip 108.7 s first run, 43.1 s with cache (old pipeline measured 277 s on this clip but with a throttled GPU, so not a matched comparison; 10 s clip was 240 s). Warm run: load 10 s, audio 4 s, UNet+decode 10.8 s, paste+encode 14 s, mux 3 s. Peak VRAM 7.41 GB. Official paste in the same script takes 39 s for paste+encode vs 14 s for tight (face parsing is slower than our ROI paste). Output vs old tight5.mp4: PSNR 46.1 dB (decoding is identical; two runs of the new code differ from each other by 48.7 dB, so the pipeline has run-to-run noise of the same size; nothing visible). Log: results/round3/p11_fast_timing_5s.log.
- Silent-audio test (`harness/eval/silent_leak.py`, 5.5 s of silence, same face): correlation of output mouth opening with the source mouth 0.11 (official) / 0.02 (tight): the source mouth is NOT copied (no leak). But lips were closed only 3.6 % (official) / 5.1 % (tight) of frames and 90th percentile opening 0.105 / 0.141, vs 32.6 % closed in the source. So MuseTalk keeps the mouth slightly open even for silence; closure failure is built into the generator, not only a speech problem.
- Literature review done (see `docs/research/15-literature-review.md`). CORRECTION to my own chat message of today: I called the Spanish-vs-English closure gap "the most interesting finding", but that claim is already withdrawn in the report (section 8). The lit-review doc is fixed.

## 2026-12-21 - P12 reference-frame test: FAILED the pre-registered rule (hypothesis not supported)
Rule and setup: `docs/research/17-p12-reference-frame-test.md`. Stock face (10 s, never looped), 53 hard sentences (28 EN / 25 ES), 293 isolated B/P/M events per arm, one fixed reference frame (closed: frame 34, lip gap 0.0 vs median 0.088; open: max-gap frame) replacing MuseTalk's usual reference (= the current frame, real mouth visible).
Failed-closure share (events whose lip gap stays above 0.61 x the median speech gap): A stock 0.116, B closed-ref 0.164, C open-ref 0.147. Paired differences with 95 % intervals over sentence pairs: B-A +0.047 (0.018 to 0.080), C-A +0.031 (0.000 to 0.063), C-B -0.017 (-0.046 to 0.014). EN: A 0.125 / B 0.184 / C 0.191; ES: A 0.106 / B 0.142 / C 0.099. 90th-percentile opening: A 0.173, B 0.185, C 0.157. Rule 1 (B must be >= 0.10 better) fails; B is slightly WORSE; C also not better, so no sign that the mouth state of the reference matters. Guard checks (SyncNet) not run because rule 1 failed. Also: A's failed share is only 0.116, so with this (loose) event metric there is little to fix on speech. Note the two closure definitions: the event metric counts a closure as success when the gap falls below 61 % of the median speech gap (loose); the earlier "closed frames" fraction uses a strict absolute gap and was 0.7 % on the 5.5 s clip. Both are proxies; what the owner sees is what counts.
Reading: swapping in a fixed reference from another frame slightly hurts, probably because it no longer matches the current pose. The model does not seem to copy the mouth state of its reference. Closed hypothesis; logged as a negative result. Data: results/round3/p12_*_events.csv, p12_summary.json, p12_analysis.log.

### 2026-12-21 (afternoon): P13 mask-margin sweep result, independent audit, P16 queued
- P13 done (288 clips, one presenter): tight paste loses 1.28 LSE-C vs the usual paste at margin 7, 1.06 at 14, 0.80 at 24. Rule failed for every margin: no "good middle". Chin detail is 0.99 vs 0.25 (by construction).
- Independent audit (agent, `docs/research/lit/E6_independent_audit.md`): found (1) my "two faces" were one face (stock clip = first 10 s of the presenter clip); (2) tight-paste sync cost was missing from the claims table; (3) the eye tests used the footage's own speech, so they never tested dubbing; (4) the P8 "clear win" is 2 pairs and one rater. All four are accepted. Report section 7/8/9 corrected. Withdrawn: "tight paste keeps sync", "two faces", "dozens of tests", and the strength of the "preferred in blind side-by-sides" line.
- Next: P16 (does real jaw motion in the frame explain the sync loss? 5 source windows incl. a frozen one), then P14 (audio advance) and P15 (mode vs sample latents), presenter only.

### 2026-12-21 (evening): P16 - my explanation was wrong
- Expected: tight paste loses sync because the real jaw keeps moving to the old speech; freeze the source and the loss disappears. Result: with a frozen source the loss is still 0.78 (was 0.90-1.39 on moving footage) and it does not grow with jaw motion. Rule failed; hypothesis withdrawn as the main cause.
- Next separator: P17 (the footage's own speech). If the loss stays there too, the cause is the paste itself (seam/blur/no generated jaw), not the source.
- Side observation, not yet a claim: a still source scores ~1 point higher for both pastes. Needs a control (SyncNet might just like still heads).
- Correction: freezing the source also froze MuseTalk's input frame, so the '~1 point higher' side observation mixes two causes. See `research/lit/G1_what_syncnet_sees.md`, which also says SyncNet looks at the whole face plus neck, not just the mouth.

### 2026-12-21 (night): P17 - with his own words the tight-paste penalty almost vanishes
- Gap usual-vs-tight: 0.11 with own speech, 1.28 with new words in a computer voice. So the paste itself (seam, blur) is not the problem.
- Open: voice type vs word mismatch (P20, queued). The +1 frame lag also mostly disappears on own speech, so that claim is narrowed.

### 2026-12-21 (night): P19 - the missing piece is the jaw
- Adding only the generated jaw/chin back recovers 83% of the lost sync score; cheeks 21%. Rule met. It costs the real skin texture on the chin.
- New idea (P21): move the real chin pixels to follow the generated jaw instead of pasting them.
- P20: his real voice on the wrong moment of footage loses 1.42, so the words not matching is the cause, not the computer voice. Full chain: matching words 0.11, mismatched 1.42, jaw added back recovers 83%. The "+1 frame lag" looks tied to the computer voice.

### 2026-12-22: owner's first look at the jaw warp; work paused by owner
- Blind 4-clip, 3-way video (usual paste / mouth only / mouth + warp; letters shuffled per clip; key in ai-video-work/review/warp_blind). Owner: "loved C, A was good, B I didn't like"; "surprisingly good". Per-clip picks not yet given, so no method can be named the winner. 4 clips, one rater, one face.
- Owner's view: novelty does not matter; what matters is that it works, can run on small hardware and can be optimised.
- Paused: P23 (8 new faces) after es_marta and es_jordi were generated (nothing scored); P14/P15/P18 not started. Resume with harness/overnight/run_p23.sh, then run_p14_p15.sh and run_p18.sh (each waits for the one before; finished clips are skipped).

### 2026-12-22 (night): P23, eight new people
- Jaw effect repeats on all 8 faces (adding the drawn jaw recovers 0.77). This is the first result here that holds across people.
- "Tight paste only loses when words mismatch" holds pooled (0.91 vs 0.15) but only 5 of 8 faces, so the pre-set rule failed.
- The warp is weak on new faces (0.30), worse for the headset-mic speakers. Rule failed.
- P25: the warp fixes work on 8 new faces: recovery 0.50 (upper lip held + constant movement removed) vs 0.33 for the first version. Pre-set rule passed. Not yet judged by eye.
- P26: protecting the headset mic keeps sync but does not explain the weaker Spanish results. Speed profile: face landmarks and the warp take most of the time, not the model (`research/33-stage-profile.md`).

### 2026-12-22: first outside viewer judges the warp (blind morning video)
- Rater: an external person, replaying clips several times (relayed by the owner). First pass: hard to tell the versions apart. Exact words in `results/round3/morning_ratings.csv`.
- Three-way clips (usual paste / mouth only / warp v2): 5 of 8 could be ranked. Warp v2 came above mouth-only 5 of 5 and was never last (first 3 times, last 0). Against the usual paste it won 3 of 5. On clip 2 the owner's own order put warp v2 first (4 of 5).
- 3 of 8 faces (en_omar, es_gema, en_sudha) were unusable in every version: mouth does not follow, or it covers the microphone.
- Mic protection (p7) preferred over u7 on es_gema; no preference on es_marta.
- Faults named: hole or patch at the mouth sides (mouth-only mostly), shadow over lips, pasted area not blending with the face, blur and soft teeth in the usual paste, mouth over the microphone.
- Limits: one outside rater, 5 ranked clips (5 of 5 has about 1 in 16 odds by chance, two-sided). A lead, not a proof.

- Why the 3 faces failed (my reading of 5 frames per clip, not tested): es_gema's microphone arm crosses the mouth in the original footage (usual paste wipes the mic, tight paste leaves a grey smear); en_omar has a goatee (usual paste wipes it; tight versions keep it, the lips look painted and there is a dark blob under the lip in two of them); en_sudha is the only 720p source, soft and turned to the side (all three versions look alike, mouth is a blur). So footage quality and what covers the mouth may matter more than the paste method.

### 2026-12-22 (afternoon): owner's scope decision, hole cause, fix on tuning clips
- Owner: this is a very lightweight setup; people usually have no microphone across the face. Such footage is NOT supported; accept that some things will not work. The automatic checker may see things that are not there; people's eyes decide.
- Hole beside the mouth: the tight paste ends just past the real corner, and the tip of the old corner line stays behind (the model's mouth is often a bit narrower, clearly so on the presenter).
- Fix K=10 (wider paste at the corners), 5 tuning clips: flagged frames 16.6 % to 3.0 % (K=6: 9.7 %, blur control: 13.4 %). By my eye the dot on the presenter goes or fades; one faint dot remains; no change for the bearded face. Held-out test running.

### 2026-12-22 (evening): speed re-measured, faster drawing step fails its rule, dark lips
- Much of this morning's slowness was the throttled processor: the same code now takes about 5 s for a 3 s clip and about 16 s for a 10 s clip.
- P28, drawing only the lower face: nearly twice as fast for that step, but it broke the picture rule on the bearded face. Part of that is fine stripes on the shirt collar moving slightly. Rule stands as failed; switched off by default.
- P29: the model draws lips too dark, and our colour match made it worse on beards. Fix: LSE-C 4.29 to 4.35, difference +0.06 (-0.02..0.13), 29 clips, sync rule met. Blind video waiting for the owner.
- P28 timing: 10.9 s for a 10 s clip with everything on, against 16.0 s. Sync unchanged, but the picture rule failed on one face, so it stays optional.
- Owner (evening): likes the current videos, wants shorter updates. Next: the lips are too smooth.

### 2026-12-22 (evening): owner's decision, speed is good enough, quality only
- Owner: clients value quality, not generation speed; HeyGen takes about 5 minutes for a 30 s video (owner's figure, not checked). Minutes per clip, or even overnight, is fine as long as people can retry. Stop speed work.
- So the faster decoder (P28) is parked. Slower, better options are back on the table: LatentSync 1.6 (512 px, already installed), more passes, several tries and pick the best.
- After quality: the other things a product needs.
- Owner decision (2026-12-22 evening): NO training of our own model, not even the one-night trial. Reason: the goal is a very good, working tool on small hardware for this commercial use, not research prestige, and nothing that might be worse. Owner also saw "weird overlaps" on some P30 pictures; which ones is not yet known.

### 2026-12-22 (evening): owner's first look at the P30 video (phone, a few clips, no pair-by-pair answers yet)
- Old and new look "really, really similar". No flicker that gives it away. Some odd teeth, only when looking closely. Following the speech: "insane how good we've gotten".
- Remaining faults: shadows / overlapping lips on the Black speakers, slight overlap on one white woman ("4th video", pair not confirmed); none seen on the other white faces.
- Thin blurred band around the lips is noticeable, but far smaller than the full-face blur of the old paste.
- Owner's target: a 45-second clip with some movement that can be posted on social media. Also asks how much footage of a person is needed, and for more faces and real viewers.
- Reading: first impressions only, not blind answers. "Very similar" means the package has NOT been shown to be better. The rule in doc 38 stays open.

### 2026-12-22 (night): slower model against ours on 31 held-out clips (P31, P32)
- LatentSync 1.6 drew pale "ghost lips" on one man. Cause: guidance 2.0 (how hard it is pushed to follow the sound). At 1.5 nearly gone. My first guess, that it came from seeing the old mouth, was wrong.
- Showing it a closed-mouth frame as the example gave better sync on both clips tried. The design check found a bug in this (wrong example frames in the last half second); fixed before the big run, the earlier 5-clip numbers stand with that fault.
- 31 new clips: follows the speech better by the score (6.77 against 4.98), copies the old mouth a bit more, opens the mouth less, lips flicker a bit more. Waiting for the owner's eye: 14 blind pairs.

### 2026-12-23: owner's answers on the two models, and what matters most to a viewer
- LatentSync picked in 10 of 12 decided pairs (doc 40). The second lip edge in ours came from our own paste, not the model (doc 41, fix under test).
- Owner: the lip overlap "just kills it", you obsess over it and stop seeing anything else. LatentSync on the older man with thin lips: slower lip movement, slightly weird, "but definitely realistic".
- Reading: one obvious fault costs more than slightly weak movement. Remove glaring faults first, then improve movement.

### 2026-12-23 (evening): the combination of the two models on 31 held-out clips (P35)
- Idea: our model draws the movement, LatentSync repaints only the last third. On 3 practice clips it beat both. On 31 new clips the sync score is a tie with LatentSync (+0.05, -0.77..0.48), so two of the three measured rules failed.
- What did hold: it copies the old mouth about half as much, and it takes under half the time (about 2.5 against 5 min per 3 s clip). Mouth opening is wider on average, not certain.
- One bearded man gets worse on every number. Cause unknown.
- Lesson: 3 practice clips were too few to believe a gain of 0.5.
- The design check caught two mistakes of mine before the run: "new" people who were not new, and a tie rule that favoured my own idea.
- Waiting for the owner's eye: 16 blind pairs.

### 2026-12-23 (night): owner's answers on the combination (P35), and why it smudges
- 16 blind pairs: combination 6, LatentSync 7, no difference 3. Not better, so LatentSync alone stays the base. Most pairs were called very good on both sides.
- Pattern: the combination loses all 4 clips of the bearded man (smudging, moustache partly erased). LatentSync is criticised for lips that do not open.
- Measured: less fine detail above the lips than LatentSync on 16 of 16 clips. The repaint does not put back what our draft lost.
- The owner sees fuller lips on dark skin as the weak spot of both versions. Only two such faces so far, so the cause is open; more faces needed.
- 45-second rehearsal (P37): the chain runs to the end on the laptop, after fixing a one-frame mismatch. About 40 minutes for the slow step.

### 2026-12-23 (night): owner on the 45-second rehearsal (P37)
- Lip sync "seemed good", overall good, but strong "diffusion" around the mouth, most when the head moved. "Not fantastic". It used the combination that smudges.
- Checked: detail left around the lips is 64 % of real when the head is still and 59 % when it moves fast (rank correlation -0.2). So the smudging is always there and slightly worse with movement. No worsening over the 45 seconds. LSE-C 5.74, in the range of his short clips.
- Owner's guess that the older man would look better is untested at this length.

### 2026-12-24 (night): mixing the two models further did not pay off; now working on LatentSync itself
- Draft only for the mouth opening: no smudging any more, but the mouth opens no wider either. Dropped by a rule written before the run, which saved about 4 hours of computing.
- What we learned from P34 to P36: few repaint passes keep the movement and the smudge, many passes remove both.
- Two new people (Twi and Igbo speakers, CC BY 3.0) added, to see whether trouble with fuller lips and dark skin is general.
- Owner's bar: quality first, free, fast enough; not perfect, "even 80b ai video models struggle with certain things".
- P39: giving the model an open mouth of the same person as example makes it open the mouth more (64 % to 88 % of real). Owner, blind on 5 pairs: "top-notch", new one better on 3, old on 1, same on 1; "massive improvement" on the face that was hardest before. One odd half-closed mouth in a pause. Held-out test on up to 30 clips and 6 people started that night (P40).

## 2026-12-24, 09:20 - P40 overnight run finished, eye test open
30 of 30 pairs made. By the scores the open-mouth example (at least 0.6 s away) opens the mouth more in 29 of 30 clips (0.206 against 0.152, real 0.236), the sync score rises, and copying does not rise. The scores decide nothing: the blind video went to the owner in three parts. Details: `docs/research/47-p40-open-reference-heldout.md`.

## 2026-12-24, 11:45 - P40 part 1 answered; sudden flickers traced to block borders (P41 started)
Owner's answers on 10 of 30 pairs: open-mouth example 5, old 3, two pairs thrown out (music without speech, my mistake in picking the audio). Not enough to decide. Main fault now: sudden flickers. LatentSync works in separate blocks of 16 frames; about a third of each clip's biggest jumps sit on a block border (chance 5 %). Practice run started with moving and with overlapping borders. Details: docs 47 and 48.

## 2026-12-24, 14:00 - The owner's own face, first 14.5 seconds (open-mouth example + moving block borders)
Phone video 720x1280 filmed outside, dubbed with a separate recording of the owner's voice. Not a blind test, one clip.
- Owner: "absolutely insane", "it's something I would post", lip sync and pauses feel natural, face and surroundings "insanely well done". Faults named: "slight diffusion" around lips and teeth, "slightly weirdish things around the mouth", and a weaker jawline than the real one.
- Measured: LSE-C 5.36 (the original video with the same sound: 0.80). Fine detail around the mouth 78 % of real. At 4.6 s the mouth goes from wide open to shut in one frame.
- Found and fixed before sending: the generated picture replaced the buildings beside the jaw with skin colour. Pasting only inside the real face outline (`face_only` in `p32_render.py`) brings the background error beside the jaw from 11.2 to 3.0 and the shimmer there from 4.9 to 2.8 (grey levels of 255). Not used in the P40/P41 comparisons.
- Time: 28 minutes for 14.5 s of video, plus 17 minutes of preparation once for the whole 45 s video. RTX 2080 Super.
- To check: is the weaker jawline from the model or from the new paste?

## 2026-12-24, 15:00 - The owner's full 45 seconds; flicker test restarted
- 45.2 s made in three parts (28, 32 and about 26 minutes), joined at speech pauses at 14.5 s and 31.5 s. A small mouth jump is visible at both joins in the stills. Sent to the owner.
- The piecewise memory code gives the same picture as before (mean difference 0.013 of 255, limit 0.05), so the P41 held-out run may start.
- The graphics driver reset at 14:53 (event 153) and stopped that run during its first clip. The same event is logged four times earlier since 17 December. Cause unknown. The run now starts again by itself, at most 4 times, and keeps finished clips.

## 2026-12-24, 20:15 - Friends saw the owner's clip; two paste fixes
- Lip sync "excellent". One friend noticed nothing; another recognised AI by shadows on the cheeks that go soft or jump. The owner finds their own clip softer than the presenter's.
- Measured: the owner's clip does not lose more detail than the presenter's, but has the most shading movement added by the model of all 7 people. Details and the two fixes (real skin with calm shading on the cheeks; mouth sharpened to the level of the person's own footage): `docs/research/50-p42-calm-cheeks-crisp-mouth.md`. Blind three-way video sent.
- The laptop went into standby at 15:35 (screen off) and slowed the flicker test by more than half until 20:03. Timings from that window are not valid.

## 2026-12-24, 20:40 - The cheek fix failed the owner's blind test
Owner picked B, the OLD version, because it has fewer odd shadow changes ("quite similar" otherwise). The cheek fix is dropped. Its score had improved by construction; the total shading movement on the cheeks actually rose from 2.25 to 2.49. Likely reason (untested): the real cheeks still move to the old words. The lip sharpening was only shown together with the cheek fix, so it is still untested. Details: doc 50.

## 2026-12-24, 21:35 - Flicker test: moving block borders pass on 28 new clips
Jumps at block borders almost gone (0.96 to 0.13), the three biggest jumps of a clip 17 % smaller, lip opening and detail the same, sync score a little higher. The biggest jumps are now back at the level of the plain model, not below it. The owner's blind answers on 20 pairs are open. Also started: P43 (doc 51), do the remaining jumps come back with another random start?

## 2026-12-24, 22:55 - Is the twitching luck? No. But the twitch score itself was flawed
A second random start gives the same fast movements at the same moments (0.99 on a scale from 0 = chance to 1 = identical; 12 clips, 6 people). Checking why: the real mouths move about 40 % more than the made ones (4.3 against 2.8), so the score cannot tell a fault from normal fast speech. The fix at block borders stands; "smaller twitches" as a claim is withdrawn. Details: doc 51.
Where the softness comes from (`harness/eval/p44_compressor.py`, 12 clips and the owner's): the picture compressor alone keeps 94 % of the finest detail in the lower face (92 to 96), the finished clips 64 % (owner 59 %). So the loss is in the repainting passes, not in the compressor. Next: P44.

## 2026-12-25, 00:40 - Softness: two tricks tried, one dropped, one going to the owner's eye
- P44, "tell the model there is less noise than there is" (known trick from image making): too weak at 5 and 10 %, glassy chips beside the mouth at 20 %, picture destroyed at 35 %. Dropped after 2 clips; no long run made. 40 passes give the same picture as 20, so softness is not a matter of too few passes. Details: doc 52.
- P45, put the person's own pores, hairs and lip lines back: fine detail is taken from the real frame of the same moment, bent to fit the new mouth, and replaces the made fine detail. Needs only the processor. Visible on the 2 of 6 people whose footage is sharp, and on the owner's lips; no visible change on soft footage. Faults found and fixed on the way: old lip line, streaks, bright outlines in hard sunlight, a fading mole. Blind test open. Details: doc 53.
- Practical lesson: the finished clip can only be as crisp as the footage. Film sharp, send the original file.
- P46 running: do 10 or 14 passes give the same picture as 20 for half the time? Doc 54.

## 2026-12-25, 01:25 - Half the passes: practice fine, bigger test running
- P46 practice (4 clips): 10 passes against 20 cost almost nothing in lip opening, sync score or detail; whole run 39 % shorter (236 s against 387 s), not half as first guessed.
- An independent check of the design found that our border score looked at the wrong frames for 10 passes: the border had moved, not grown. Measure changed before any of the 28 clips was made; the change is written down in doc 54.
- P45 (own skin texture): sent for a blind test. Numbers show a small gain in detail and more frame-to-frame change than real skin. It takes about 2 minutes for 14.5 s, not seconds.

## 2026-12-25, 01:55 - Own skin texture: a mild preference, not proven
- Owner's blind answers on 10 pairs: 6 for the skin version, 2 for the old, 2 same (p = 0.29). On their own clip they picked the old one but "don't really see the difference". No claim; kept as an optional step for sharp footage.
- The owner still sees mouths going soft when the face moves (presenter_1, both versions). That is the next fault to chase.
- The owner approved the download of two voice models (Qwen3-TTS, CosyVoice3) and copying their own voice on this laptop.

## 2026-12-25, 03:00 - New direction from the owner: small first, then fast
- Target is one clip of 5 to 8 s for social media hooks. What counts most is how many gigabytes it takes, so that a phone or a weak laptop can run it. Time comes second. A slight loss is fine away from the lips; lip sync may not suffer. English only for now.
- Voice trial 1 (doc 58): in English both cloned voices sound proper to the owner, intonation a little flat. Spanish came out with a Mexican or an English person's accent. Going on with Qwen3-TTS, about 4 times faster. Trial 2 (calm against lively voice sample) is with the owner.

## 2026-12-25, 05:25 - Half the passes holds on 28 clips; the model at a quarter of its file size passes practice
- P46: 10 passes against 20 on 28 clips of 6 people: all seven measures inside limits fixed beforehand. The loss is small but steady: lips open about 3 % less, in all six people, and finest detail is about 1.4 % lower. The block border shows at another frame than before, not more strongly. An independent check agrees with the numbers and made us drop the words "no loss found". 45 % less time, measured back to back. 12 blind pairs are with the owner.
- The file of the main network halves without any change (5.07 to 2.54 GB): it was stored in 32-bit and always ran in 16-bit.
- P53 practice: with 8-bit weights the file is 1.27 GB and the graphics memory held falls from 4.3 to 3.0 GB; scores and stills are the same on 4 clips.

## 2026-12-25, 10:45 - A night of shortcuts: two survive, five fall
- Survive practice: the 8-bit file (1.27 GB) and 7 passes instead of 10. Now being tested together against the original 20 passes (doc 59).
- Fall: leaving out the "run without sound" (it is what keeps the lips on the sound: sync drops in every clip), computing only the lower part of the picture (darker chin), 4-bit weights (skin tint).
- Sharper example frames make the owner's most criticised clip a little crisper for free, but turned part of a shirt collar into skin in another clip. All our scores looked fine. Only the whole picture showed it, so whole frames are now part of every check.
- The laptop fell into standby at 06:38 and everything ran three times slower until 10:34. Pictures are fine, times are not used. Keep-awake does not wake a laptop that is already in standby; a touch on the mouse does.

## 2026-12-25, 12:35 - The small version holds on 28 clips
- P54: 7 passes and the 1.27 GB file against the original 20 passes and 5 GB file, 28 clips of 6 people. No average got worse by more than the limits set beforehand; the sync score is level and the lips open slightly more (+0.008), on average nearer to the footage. One measure ("stuck" skin texture) is undecided, mostly because of a single clip.
- Not yet done: time and memory test (running), looking at whole frames, blind pairs for the owner.
- Independent check: sound, with corrections. Two things I had not said: in one person (ig_valentine) the lips never fully close with the small version, and the jump between blocks grows at one position (by 0.11).

## 2026-12-25, 15:00 - Softness is not the price of the small version
- First 8-second clip with the small version, one run: no drift, no clear jump in the numbers, 6.7 minutes, 3.5 GB is enough and 2.8 GB is not. The mouth and beard are softer than the footage. The original 20 passes are just as soft on the same clip.
- Guess: the model goes soft when the head in its example frame stands differently. Checked on 28 finished clips without making new ones: wrong. Dropped.
- Whole frames of one clip per person: clean. 12 blind pairs and the 8-second clip are with the owner. A friend of the owner found the video of the owner "really good".

## 2026-12-25, 15:45 - Sharper examples: free, small, rarely useful
- Only 6 of 28 clips have clearly sharper example frames to offer, so only those were made. Two of them gain detail, four hardly change; lips and surroundings stay fine. Kept because it costs nothing.
- The slow speed block was repeated: 176 s for 3 s of video, against about 420 s with the original.

## 2026-12-25, evening - The owner picks the original on their own clip
- Blind pair of the owner's first 14.5 seconds: they chose the original 20 passes after first saying the small version, which shows "a little bit too much diffusion". Our detail score sees no difference. One pair; the 12 pairs decide whether the small version stays.

## 2026-12-25, 16:20 - The small version stays; the voice depends on luck
- 12 blind pairs: original 3, small version 1, same 8. The owner was "fully lost" and could not say what had changed. The small version stays by the rule, but the few choices lean to the original, and so did the owner's own clip.
- My mistake: the pairs were shown small and compressed twice, so the owner could not tell diffusion from poor video. Next test: full size, sharp footage, fewer pairs.
- Voice: calm and lively sample won once each. One take was "really bad", another "really good", with only the random seed changed. Next: several takes, keep the best.
- Running: the owner's clip with the small file but all 20 passes, to see whether the passes or the smaller file cause the softness they saw.

## 2026-12-25, evening - Ten passes, and the cheeks really are smoother
- The small file is not what changes the picture; the fewer passes are (P57). Shown 7, 10 and 20 passes on their own face, the owner found them nearly the same but put 7 last (an odd lip moment). By the rule 10 passes with the small file are now the default.
- The owner felt their cheeks look diffused. True: a quarter of the finest skin detail is lost there and the cheeks are a little redder, in every version. Two earlier repairs did not convince them.
- Voice: 4 of 6 new calm takes good, 2 terrible. The pitch-only filter failed its rule. Three hooks with feeling are out for listening.

## 2026-12-25, night - Back to seven passes; feeling costs the voice its likeness
- The ten-pass version was run on 28 clips of six other people. Two values broke limits written down beforehand (a jump gathered at one place in time, and the skin colour of one person by a hair). So ten passes are out and the seven-pass version, which passed every average on the same clips, is the default again. The small file is not to blame. The owner had liked ten slightly better on their own clip, but called the difference nothing major.
- Cheeks: the repair that looked good in numbers is invisible to the owner. Left out, cheek work stops.
- Voice: of six takes with feeling only one sounded like the owner. Two automatic judges (pitch and speed; a voice fingerprint) failed their rules. Out for listening: eight takes, calm against lively sample, nothing filtered.

## 2026-12-25, late night - The voice problem was the sample, not the model
- The owner's voice was copied from a calm recording, and lines with feeling came out like someone else. A speaker recogniser found inside a file we already had made this measurable: it clearly tells the owner from other people.
- Five ways of making the voice and four samples of the owner were compared, 30 takes each. Simply giving the model the lively part of the same recording (best: calm and lively together) removes the takes that a speaker recogniser scores as another person (the owner has not confirmed this by ear). Clever detours, such as converting the finished take into the owner's voice, are not needed.
- Shrinking the voice file to 4 bits breaks it. Gentler versions are being tested.
- First complete hook, from typed text to finished video in the owner's face and voice: about 8 minutes on the laptop. The eyebrows keep the mood of the original video.
- Before pushing everything to GitHub, a private sentence was removed from the history that had not been online yet.
- On four scripts not used before, the combined sample again sounds more like the owner, but it got a small word wrong in 4 of 32 takes, one more than the rule allowed. So every take needs an automatic word check.
- A 6-bit voice file (2.31 GB) passes just inside the limits; being repeated on the new scripts. Two other files were made that the program could not open: 60 takes queued without trying one first.
- The 6-bit voice file passed again on the new scripts and is now the standard: 2.31 instead of 2.70 GB.

## 2026-12-26, night - The voice step was the memory peak
- Measured for the first time: the voice step took more graphics memory (4.8 GB) than the lips (3.7 GB). It only needs 2 GB while speaking; the jump comes when the whole sound is unpacked at once.
- Unpacking in pieces of 4 seconds saved the most but clicked at a join. One piece of 10 seconds has no join for a hook and needs 3.3 GB. Same voice, same words.
- All models together went from 4.4 to 3.8 GB on disk. The programs that run them are now the bigger part.
- Better still: pieces that remember the one before. No clicks, any length, 2.5 GB. Same voice in 62 of 62 takes.
- Mistake found: the voice program ignores misspelled settings without a word. Three settings noted as useless had never been on. One of them is the solution above.
- The same program works without a graphics card in 327 MB, about 36 seconds per line, but wants almost 7 GB of ordinary memory.
- One command now turns a line of text into a checked recording: wrong word or wrong voice, and it makes another. Ten new hooks, ten takes that pass our own filter, two of them at the second try. The owner has not heard these yet.

## 2026-12-26, early morning - The owner is not satisfied with the voice, and they are right
- Asked whether we had analysed the voice properly. Honest answer: no. Two models were compared on one or two takes, and every later choice followed a likeness score that never agreed with the owner's ear. A listening study from October 2026 finds that such scores hardly follow listeners at all, and another finds that copies smooth non-native accents away.
- New approach: let the copy say sentences the owner really said and compare. First result: our copy talks about a quarter faster than the owner. Longer and shorter samples of the owner do not repair that. My first explanation (the sample is too long) did not hold up in the test.
- Mistake caught before anyone listened: the first takes used a dull, low-quality copy of the recordings, and my notes had the two recordings swapped. All made again.
- Next: the owner listens blind, with the real recording hidden among the copies. Two more models wait for the owner's yes to a download.

## 2026-12-26, midday - Two more voices, and the fair listening test goes out
- The owner said yes to VoxCPM2 and IndexTTS-2.5. Both work on the laptop. IndexTTS talks slower than the owner on every line, VoxCPM2 a bit faster, Qwen still the fastest.
- Sent: 30 clips, four copies and the hidden real recording for each of six sentences the owner really said. The owner's ear decides, by a rule written beforehand.
- The 32 waiting commits were pushed after a check that no private words were in them.
- The owner listened to one sentence of six and stopped; three minutes is too long. On it they recognised their real recording, called Qwen and CosyVoice great, VoxCPM2 good and IndexTTS "not even me". One sentence decides nothing by the rule, but the two new, heavier voices are dropped. A 28-second A/B between Qwen and CosyVoice follows; ear tests stay under half a minute from now on.
- More from the owner: Qwen and CosyVoice are "that's me"; IndexTTS slipped into a woman's voice, which none of our automatic checks noticed. No strong emotion is wanted, only natural speech in a few variations. 24 takes of two hooks made (trial 24); the same hook differs in length by a third or more between takes. One short clip with three versions sent instead of the A/B.
- The owner's answer on the three versions: only the present voice (Qwen with the 30 s sample) really sounds like them; CosyVoice and the lively-only sample drift off in places. So after two new models, four samples and six settings the default stays, now with the owner's ear behind it. That take goes onto their video.

## 2026-12-26, afternoon - "I'd post this", and the first edited social video
- The owner about the hook with the chosen voice: "I'd post this, it even has the background street noise so it feels real." First clip they would publish.
- New direction from the owner: a MoneyPrinterTurbo-style product, engaging, and as fast as possible. MoneyPrinterTurbo cuts stock clips with subtitles and music; it has no person on camera, which is what we do have.
- First full video made: 21.8 s, face 12 s, the rest graphics from the owner's own material, captions word by word, own sound effects. About 17 minutes of work for the laptop.
- Speed: keeping the voice model loaded between lines gives the same bytes in 44 s instead of 231 s (the old way also made four takes per line, now one if it is right). Unpacking the small lip file once instead of every time gives only 3 %, so it is not used: my guess was wrong. A lip pass takes 1.9 s on a cool card and about 2.6 s in real runs, so heat costs about a quarter of the lip time.
- Second video, made by one command in 9 min 52 s (17.3 s long, 7.9 s of face). Lip scores better than in the first one. The lips were not faster per second of face: the gain is less face time and the quicker voice step. The card paused 13 times for heat, which cost roughly two minutes.
- The first video made again with the one command, same words: about 14 minutes instead of about 17. The lips took 12 of them and were not faster; the card paused 20 times for heat. Heat is the next thing to beat.

## 2026-12-26, evening: half face, half pictures
The owner liked the first two social videos ("pretty good") and set the end format: in a 20 s video about 10 s of well-made face and 10 s of pictures that fit the words, as on social media, because that also cuts the computing. Third video made (why you hate your own voice): 7.2 s of face, 16 s of pictures drawn from the person's own footage. Only the frames on screen are drawn now, and all face parts are drawn as one take: about 9 minutes from text to video for 23 s. One mistake: the first export had lips about 0.1 s off and had already been sent; found, replaced, and now checked automatically. Next: a true story with public-domain photos (the lost 1962 Mariner 1 rocket).

## 2026-12-27, night: engagement first
- The owner: quality is good enough, push for engagement, then for time; show only finished videos. Photos for the rocket story allowed. The lower clock for the graphics card waits for a click at the laptop.
- Four helpers read MoneyPrinterTurbo's source, the evidence on engagement, the ways to get our own numbers back, and current formats. MoneyPrinterTurbo never ties a picture to a sentence. The evidence about editing is thin: too many cuts seem to hurt, the point must come early, and realistic AI posts without a label are no longer recommended on Instagram.
- The rocket story was made again: 9 shots instead of 13, the rocket and the face together in the first frame, a price as headline, three openings for one body. One photo was dropped because it showed the wrong control room.
- Heat: three ideas in a row failed. The laptop can carry away about 105 W and no timetable changes that.
- Mistakes of mine tonight: three exports at once ran out of memory; an export with a wrong colour label made skin too red (seen before sending); a caption that said "my script" although the owner did not write it.
- New: drawn scenes for any topic, a checklist, a text to paste under the post, a sheet for the numbers after posting, and a writer that turns a topic plus notes into a story. The writer itself could not be tried: the program it asks is logged out.
- Later the same night: three more finished stories ("is this AI?", "stop asking for likes", "ask your estate agent"). Looking at the finished files found four faults that no check had caught (headline off the screen, empty list, late number, too long without the face); all repaired before sending. A set of three now takes 17 to 19 minutes.

## 2026-12-27, morning: real pictures
- The owner allowed reasonable downloads, so the videos now use real public-domain photos. Lesson: pick the story by which photos exist, not the other way round.
- Four new stories: Apollo 12 hit by lightning, the White House as an empty shell, the half-empty Empire State Building, houses sold by catalogue. The estate-agent video was redrawn with photos behind the drawings.
- One video with one opening takes 13 minutes from text to file, a set of three about 18.
- The Empire State set scores lower on lip sync than all the others (8.30 / 6.96), and in every part, not in one bad place. It uses another stretch of footage; the same words on the usual stretch are being made to see whether that is the reason. One pair only, so a hint, not a finding.
- Mistake of mine: I reworded a line after its voice was recorded, so the captions of one opening did not match the voice. Found by the word check, repaired, and the maker now notices this by itself.
- Result of that test: 8.03 / 7.16 on the other footage, only slightly better. The footage is not the main reason. The better of the two versions is kept.
- The generated voice talks about 30 % faster than the owner does in the sample. A slower copy of the catalogue video was made for comparison; it takes longer to make and to watch. Undecided until the owner has heard both.

## 2026-12-27, afternoon: the owner wants a livelier voice
The owner saw the four new videos: free, quick and good looking, "really happy"; got bored of comparing four. The two key things now: time per video, and a much more expressive voice ("go harder on the voice"). 2026-12-27 (afternoon): voice, trial 25 (doc 67). Seven ways to more melody, 16 lines, 32 takes each, one voice. ZONOS3-Mini with its intonation dial at 1: pitch span 11.2 against 5.7 semitones for the present voice (+5.6, 95 % +4.6 to +6.5), words right 28 of 32 for both, likeness score 0.811 against 0.834, 146 against 210 words a minute, about 1.3 GB of graphics memory. Bolder sampling does nothing. The owner's ear has not answered. Correction: the labels of the two real recordings in `voice_prosody.py` were swapped (memo 12.3, video 8.7 semitones); no earlier conclusion used them.

## 2026-12-27, evening: strong emotion for the opening line
The owner heard three versions blind and chose the present voice with the liveliest of four takes; that is now how every line is made. They want strong emotion as an option for the hook, and the highest possible likeness. Eighteen settings were tried on ten opening lines, three takes each (doc 68). What we learned: (1) a trick from a June 2026 paper, adding an "angry" direction to the voice fingerprint, does nothing with our long voice sample but works with a 5 second one; (2) CosyVoice obeys strong emotion only when asked in the exact sentence it was trained on; (3) the model that follows acting instructions acts well but is not the owner, and re-voicing its takes brings the voice back but loses half the feeling; (4) our likeness score is at its ceiling: the real owner on video scores no higher than the copy, so only ears can judge from here. One word rule was set badly (above what the present voice reaches) and was changed between trials, openly. A 12 second blind clip is with the owner.

## 2026-12-27, night: why some posts win, and the packaging
The owner calls voice and picture good enough and wants the packaging to beat the market, above all by explaining why some posts do far better than an account's usual ones. We tested the usual advice on 325,000 TikTok posts of 2,096 small accounts, each compared only with itself (doc 69, rules written first). Hook words, questions, numbers, length and posting time explain under one percent. What does stand out: a video similar to the account's own hit becomes a hit again in 27 % of cases, a different one in 15 %, and four of five hits never get a similar follow-up. This is not proof of cause. A first learning step is built on it. Real "why" comes from testing: Instagram lets a program post trial reels to strangers and read who leaves in the first three seconds, and we can make three openings cheaply. Found on the way: the face finder inside the lip step may not be used commercially and has to be replaced before anyone sells this.


## 2026-12-27, late night: which market first, and does copying trends pay
The owner wants the high-level choice settled with data before any building. Ten markets were compared (doc 70, page `docs/pages/first-market.html`). Proposal: estate agents as the face, paid for by offices and small agencies, web version first. The choice wins 95 % of random weightings but only 49 % when my own scores are shaken too, so it is a bet. We also tested the owner's idea of reusing what is hot elsewhere: words, sounds and tags give only 5 to 7 % and timing hardly matters; whole formats could not be seen in the data. An exciting +305 % for long shared lines was one meme by a few accounts and was dropped. The owner has not decided yet.

## 2026-12-27, late evening: free app, lower cost, Spanish, clean licences
The owner set the direction: the app is free, web version first, laptop version later, no business talk for now. Orders: cut the compute cost, get Spanish right, replace every part that may not be used commercially. They did not trust my server cost, and were right: I had charged a server for this laptop's cooling breaks. For the real 26 second video it is about 1 cent of electricity at home and 5 to 10 cents calculated for a server; over half of that video is pictures, which cost almost nothing. The face finder, face points and fonts were replaced by free ones and a first finished video was sent. Four passes look as good as seven on four clips. Spanish from an English sample has no accent of Spain; a two-step sample gets most of it. The owner's ear is still to come.

## 2026-12-28, night: free parts, four passes, Spanish that is awake, and the bill
The free face finder passed on 28 clips and is now the standard. Four passes instead of seven also passed, for each of the six people. The owner heard the Spanish voice: theirs, "kinda", but sad. Reason found: the voice copies the mood of its sample, and I had chosen a flat one; a livelier sample and the best of four tries repaired it, and a first full Spanish video was sent. Two deep searches were made at the owner's wish. Cheapest cloud: a small card at $0.15 an hour, about 2 to 3 cents a video, and a free monthly allowance to start with. New ways to cut the work: together perhaps two thirds less than with seven passes, all still to be tested. The owner likes the free start.

## 28 December, night: a story instead of facts
The owner would not post the excited video: the voice had feeling but did not sound natural. The new one uses their normal pitch and a script written like speech, built on what the storytelling search found (doc 81). The clothes change (blazer) was rejected on sight and is closed. The trimmer for silences cut a final "s" at first; the word check caught it before the video went out.

Two speed ideas failed the same night. Compiling the lip network made it 11 % slower on this card. Drawing every second mouth and rebuilding the others kept the picture but lost too much sync, also with the fastest part drawn in full.

## 28 December 2026, afternoon
The laptop had stood idle since about 5:50. The owner asked whether the outfit swap was really dead ("could be nice"), so it gets one last try: a real garment photo on one still frame. Of three garments one looked usable to me (leather), one had its hanger copied, one failed. The owner judges the picture, because my eye was wrong last time. A third story video, about words in home listings, is made; one line was reworded because "Granite's a fact" was heard as "granted, it's a fact".

## 28 December 2026, evening: the opening is the flat part
The owner would "100 % post" the haunted-house video and says the voice is theirs, about 60 % of the way: for an audience they talk more excitedly. Measured against their real recordings, the body of our stories moves like them, the opening lines do not. Two tricks helped little; making 12 takes of the opening and choosing the one that stresses its words most helped more. The pictures were too much, so there is now a rule for calm. The clothes change is closed. The script writer had still been working by the old recipe of listing facts; it now asks for a story. My first run of the checks failed because the path to the sound tool was missing.

## 28 December 2026, evening: verdict on v17, and Spanish
- **The owner on v17 (listings, English):** "really strong", "super strong"; the opening is still "me like chill", and one word had the wrong tone for its meaning. So picking the opening by word stress (trial 34) did not give the excitement it was meant to give, although the number went up (L 0.9 against -0.6).
- **New priority: Spanish from Spain.** A retrained version of our own voice model for Spain exists since 27 December (Apache 2.0). It is packed and ready to test (doc 86).
- **Simpler than planned:** people will speak Spanish in their own clip, so no voice has to cross from English to Spanish. Trial 35 stopped half way for that reason; trial 36 tests real people from Spain.
- **Trial 36 result:** our present voice model works from real Spanish recordings of three people and beats the retrained Spain model for all of them (likeness, words). One of three passes every rule set before, the others miss narrowly. A Spanish video from the owner's own recording is being made.

## 28 December 2026, late evening: Spanish is good, now make it faster
The owner would post the Spanish video: "it feels like my voice". But 5 minutes for the voice and 12 for the video is too long, and they asked whether work from earlier videos could be copied. Looking at the log showed that our store for exactly that had not been used at all in this video: the program had chosen a piece of their clip that no earlier video had used. Fixed. The same video with the store filled and three passes instead of four took 7.4 minutes instead of 11.7 after the voice. Three more ideas are being tested (doc 87): the voice checks on the graphics card, the first drawing pass looked up from earlier videos, and a cheaper last step.

**Result of the evening.** From text to finished Spanish video: 11.1 minutes instead of 16.4, about 10.5 with the last change, with the same lip score. The owner's idea is half right: everything that depends on the person's clip can be copied into the next video, but the mouth movements cannot, because the same sound does not give the same drawing twice. The best find was small: a picture decoder can skip the forehead if the averages it normally takes over the whole face are measured once per person. The same trick did not rescue the forehead cut in the lip network. That idea is now closed. One comparison had to be thrown away and repeated, because the new clips used another face finder than the old ones.

## 29 December 2026: what is missing from 80 to 100
The owner puts the videos at 80 %. Two suspicions were measured. The voice often gets the melody of a short question wrong, and picking from four tries does not cure it. The head not moving with the voice turned out not to be a provable fault. A third thing showed up on the way: the Spanish recording the voice is copied from is very calm, about half the melody of the English ones or less, and the copy takes over that manner. The owner now says the voice is "not even close" to theirs, a day after saying the same sound felt like their voice; it is open whether the Spanish note is them at all.
The owner also asked for parts that can be swapped. The voice can now come from our own model, from an ElevenLabs account or from a recording the person reads themselves, and there is a light, a normal and a best level.

## 2026-12-29 - Voice training, bad recordings, MoneyPrinterTurbo
- The calm Spanish voice note made a calm voice. Stretching only its melody cures that for free. It goes into the next Spanish video for the owner's ear.
- Training the voice once per person looked great in the first test in English and vanished in the second, with a better sample. Kept for Spanish only, where it helps a little. The first test had an unfairly weak sample: our mistake, found by repeating it.
- Bad recordings: noise and echo clearly hurt the copy. The free filter does not help. The app should ask for a better recording instead.
- The owner asked how we differ from MoneyPrinterTurbo and confirmed the focus: the person's own face and brand. Its users mostly complain that pictures do not fit the words. YouTube stops paying for videos that look stamped from a template, so our checker now warns when a video is built like an earlier one.

## 2026-12-29, night - From research towards something people can use
- The Spanish video with the livelier sample (`v21es`): the owner heard no crazy emotion but found the way of speaking "way more interesting". They noticed the face was there longer (77 % of the video against 58 %). New rule from them: about half the video shows the face, 58 % of the words at most. That also saves computing.
- Any AI program can now use the tool: it finds facts and writes the words, our program checks them and makes the video. The tool also plans by itself where the face and where a drawing goes. Plain words are enough.
- A link can open ChatGPT with our instructions already typed in. Tried once, not logged in: it searched the web and wrote a script with sources in seconds.
- The whole path from hearing about it to posting was drawn as a phone you can tap through. Filming and posting lose more people than the choice of AI (estimates, nobody was watched yet).
- The owner wants the tool, the repository and the research to stay general, not only for estate agents. Tried with a baker, a dentist, a coach and a Spanish baker: works unchanged. There is now a README with the parts that can be swapped.
- Why do people want this? Time, and films they made but never posted. Why would somebody leave HeyGen? In the bad reviews we read, mostly paying for mistakes. So changing one line without making everything again moved to the top (doc 95, 96).
- First video made from words alone, without anybody planning pictures: 12.4 minutes. Then one sentence changed in 4 minutes, and nothing else was touched. This is the answer to "HeyGen makes me pay for mistakes".
- The real test found two faults that 35 dry tests had missed. A failed change now gives the old video back.
- Word cards now show a small picture when a word clearly means a thing (127 words in two languages, a list anybody can extend). A first try with a big dictionary was wrong about a third of the time.
- Another voice program (dots.tts) was livelier in English but less like the person and made more mistakes. Dropped.
- An actor's excited take, turned into the owner's voice, passes the numbers just barely. The step our research called the missing one (moving the pitch first) made it worse; the plain way won.
- Letting each line hear the line before sounded like a good idea and failed: a copy of a copy stops being the person.
- The owner on the mall video: would probably post it, it looks good, but the story could be much better and the audience does not feel targeted. The looks are no longer the weak part, the words are. The tool now asks first who a video is for. Next video: a seller's mistake, told to people who are about to sell.
- Trial 48 (whole story spoken in one go) failed: the voice drifts away from the person. The seller's video is made (Michael Jordan's house, 722 s, sync 7.81) and sent; the question is whether a seller would feel meant. A price that falls is now drawn falling.
- Voice, blind: the owner takes today's voice over the acted one, which was "really bad and zesty". Acting first and converting afterwards is closed.
- The owner on stories: being true is not what counts, being exciting is; the scripts are what an AI would want, not what people may want. Asked for deep research into formats and directions per kind of customer (doc 99, running). Useful for later, not today's core.
- The owner: real "hype" pictures instead of one-colour screens, and by itself. Now: the person's AI looks at a numbered sheet of up to twelve free photos (Wikimedia Commons, public domain) and picks; the tool puts them behind its cards and above the first sentence. Choosing by title alone was tried first and is wrong: "Michael Jordan" also gives a sailor with a fire hose, "dentist" old paintings. Limits: the library is patchy (almost nothing free of Rafael Nadal), limits how often one may ask, and "public domain" can differ by country.
- Research on what people want, per customer (doc 99) is in. Checking it turned up a mistake in its first finding: "customer" had also counted every "she said". What goes with more views is a person who does something, not the word customer. Its idea for us: begin with one real moment of the owner, something to lose, a side taken, an odd detail; our own rules forbid the first. Not built in yet.
- The owner prefers the opening from an agent's own day ("She fired me", an invented example) over the Jordan one ("probably b"), and wants real estate "really hyper localized". The script writer now asks for a real moment first, remembers trade and neighbourhood after asking once, wants the place named early, and never makes up an own story. Free photos of the streets themselves exist, at least for one Madrid neighbourhood.
- The owner's decision on AI labels: nothing on the video, it looks bad; we recommend a line in the post description. The tool already wrote that line; its hand list now recommends the app's own AI switch instead of demanding it. Open: EU law asks for a notice at first sight, and nobody has confirmed that a line in the description is enough.
- The owner rejected our reading of the customer figures: people remember your name, recommend you, recognise you and trust you sooner, and a survey of the last step cannot see that. Correct; doc 100c now says so.
- Mixing subjects on one account went with almost no loss of views in our data (-1 %). Good for a tool for any subject: keep the person steady, not the niche.
- The red team (doc 100d) found that our tool could only make one kind of post, a true story with a lesson, although it is meant for any subject. True. The script writer now knows eight kinds: story, hype, opinion, explain, news, answer, own area, announcement. Place is asked only for 'own area'.
- The owner: why would a post need to be true, and if somebody wants to write their own script, don't limit them. New action 'my_script': says exactly the person's words, no rules on style, subject or facts, 8 to 160 words. The rules stay only for scripts that the AI writes, as an offer; made-up stories are allowed there too, and the person is told what was made up.
- Found by a test while building it: in long scripts one part of the text overwrote another. Fixed before any video was made. Connector tests: 53 of 53, five of them on subjects other than houses.
- Local content (doc 100b): 'something just opened here' was the best local topic in our data (+62 % views, 85 posts, split after seeing the data, so it needs a repeat). It is an option for one kind of post, not a direction for the product.
- The first video that is not about houses stopped at the word "HeyGen": the voice said it well ("Hey Jen"), but the check, which writes down what it hears, called every take wrong. Two repairs: a name with a capital inside is right when it sounds right (nine test sentences, all as wanted), and in a person's own script an odd word no longer stops the video; the best take is used and the person is asked to listen to that line. The second one has not run on a real case yet.
- Loop step 1, pain points (doc 101-1): two groups. People who don't post suffer from filming, editing and disliking themselves; people who pay for such tools suffer from limits, paid corrections and cancelling. The largest problem is not the message: about one ordinary computer in ten could run the tool (rough estimate). A new critic is checking it.
- First finished video that is not about houses (an opinion, 23 s, about the free offer): 523 s in all, with the good voice lines of the failed first run kept, so a fresh run takes longer. Its number cards were empty colour screens, which the owner had already called bland. Now every card without a photo shows the person's own scene, far out of focus and tinted, and a number gets a small drawing and its unit ("45 / seconds", "$29 / a month"). Redrawing took 79 s; the face moments are the same. The owner has not judged it yet.
- Loop step 2, the critic (doc 101-2): 12 repairs in the pain points report. The hiring study does not show camera shyness, and "simple beats free" is not proven. The count of bad reviews held (52 against 50 about money). Steps 3 (website) and 4 (user flow) are running.
- Loop steps 3 and 4 (docs 101-3, 101-4): website message and user flow. Gaps they found in the tool, checked in the code: "write it for me" needs ChatGPT or Claude, because we have no writer of our own; nobody but me can add a new person; nothing kept the computer awake during a video. The last one is repaired: Windows is asked not to sleep while a video is made (tested that Windows accepts and releases it; not tested on a laptop left alone). A new critic is checking both documents.
- First own script in a real video (a made-up story about bread, 31 s planned). The check refused all 8 takes of one line because it heard "mom" for "mum"; the new rule for own scripts kept the best take and the video went on. The two spellings now count as one word (12 test sentences, all as wanted).
- Loop step 5, second critic (doc 101-5): 13 contradictions between the website and the flow repaired; of eight weighty claims five hold and three are weaker than written. Its main point: build no window yet. First let five people make one video each with a helper, and install the tool by hand on one other computer; everything so far ran on one laptop. Its three questions to the owner are not answered yet.
- First own script as a finished video (30 s, a made-up story about bread, every word kept): 977 s in all, 63 % face. Its first version was not good enough to show: cards with only text, and one that read "Was the whole secret" (the rule cut off "That"; repaired). Wikimedia Commons is weak for everyday things: "bread loaf" gives Egyptian bread from a museum. New second source for ordinary things: Openverse, CC0 photos only, no key, 10 searches a day per computer; one test search took 1.5 s. Five photos put in, redrawn in 98 s, faces unchanged. The photos were chosen by me from the sheet, as a user's AI would; the licence is what the source states, not checked further. Connector test 53 of 53. The owner has not judged the video yet.
- One program folder instead of two. Everything outside voice and lips ran in a second folder with its own copy of torch. The same video (23 s, English) made from the lips onward with each folder: face video and sound identical bit for bit, same plan, finished files 56 dB apart (lowest frame 48), so no visible difference; same speed. Programs go from 16.1 to about 8.9 GB (the difference is reckoned from the folders), the whole tool from about 20 to about 13 GB installed. One video, one laptop; Spanish and videos with several openings not compared. The old folder stays on the laptop for research. Another 0.8 GB in the remaining folder are files that only programmers need; not removed or tested yet.
- One program folder, second check in Spanish (v21es, 5 lines): face video, sound and plan identical, finished files 55 dB apart (lowest frame 47). Passed; this closes the open point on Spanish.
- Withdrawn: "one program folder, about 13 GB". The comparison started after the voice step. In a full run the voice step failed in that folder (librosa 0.10.1 there imports pkg_resources, which its setuptools 84 no longer has), so new videos were broken for about an hour until the switch was undone. No video was made for the owner in that time. A slim copy with librosa 0.11 is being tested with a complete run.
- Slim copy of the program folder, full run passed (English, voice and lips and captions, 691 s, no file of the old folders used by the two Python steps). Made by copying the folder without libraries for programmers, web-page packages and unused model runtimes; onnxruntime had to go back in and librosa went to 0.11. Sizes: programs about 5.3 GB plus voice program 2.0 GB plus models 3.8 GB, about 11 GB installed (against 20). Packed with xz: programs 1.7 GB (before onnxruntime went back) and voice 0.6 GB, so a download of roughly 6 to 6.5 GB (reckoned; no installer). Not done: Spanish full run; the product still uses the two old folders; Chrome or Edge, Node and ffmpeg not counted.
- Processor only, lip step for 13 s of face, reckoned from one block: MuseTalk about 19 min (7.4 GB memory), LatentSync 1.5 about 62 min (10.9 GB), today's LatentSync 1.6 about 3.9 h (13.4 GB). Not run end to end (doc 103).
- Quality ladder (seven lip methods on the same lines): network time for 13 s of face on the 8 GB card from 289 s (today) down to 20 s (LatentSync 1.5, 2 passes); all LatentSync rungs held about 3.5 GB of card memory or less. MuseTalk's tight paste left a ghost lip on this talking footage. The owner's judgement is still to come (doc 103).
- First blind result on the quality ladder (owner, one 6 s clip, seven rungs): order F > B > A > E > G, the rest unusable; would post B, F or G. Unsealed: F = big1 (today's model, ONE pass), B = big4 (today), A = small4, E = small2, G = big2, C and D = MuseTalk (its own pasting). F was called surprisingly good on the lips. Complaint: in some too much of the face is softened. One clip, one viewer: it can drop rungs, not prove one pass equals four.
- Second blind result on the ladder (same clip, mouth-and-chin paste, new letters): A > F > G > D > B > E > C; C unpostable, B and E weak. Unsealed: A = big2 narrow, F = big1 narrow (1 pass), G = big4 as it is today, D = big4 narrow, B = small4, E = small2, C = MuseTalk. F: strong lips, but once the lower lip switched colour. Over both rounds the 512 px model with 1 or 2 passes was never below today's by a clear margin; the 256 px model and MuseTalk are dropped. Still one clip and one viewer.
- Lip colour repair (each lip held at the middle colour of the 9 frames around it, after drawing) on the 1-pass version: lower lip typical colour distance 1.8 -> 0.3, frames over 5 units 10 -> 0 (today's 4 passes: 0.7 and 1; footage: 0.7 and 11). Passes the number mark written beforehand; not yet judged by eye.
- Success bar chosen by the owner (29 December): any 8 GB laptop, no graphics card; overnight is fine; quality unchanged (the owner would post it). Gaps as measured: lip step about 13 GB of memory and voice step 6.9 GB on the processor (doc 58), against perhaps 4.5 GB free on an 8 GB Windows laptop (estimate); the program also assumes an NVIDIA card in places. Steps run one after another, so each must fit on its own.
- Withdrawn: "the lip step needs about 13 GB of memory on the processor" (told to the owner 29 December). The test script built the model and then read a second full copy while loading, both in 32-bit numbers, and did not use the compressed 8-bit file; the peak it printed was that loading moment. What the step needs on the processor is not yet measured.
- Pair test drawn (three new lines, one Spanish; today's 4 passes against 1 pass + mouth-and-chin paste + colour repair) and sent with names hidden; answers open. Network time 437 / 375 / 560 s against 121 / 89 / 138 s (3.6 to 4.2 times less); the whole lip step 665 / 575 / 838 s against 339 / 300 / 410 s (about 2 times less), because turning the drawing into pictures and the other work do not shrink.
- 2026-12-29: Voice memory on the processor measured with nine settings: today 6.9 GB held; a 10 s sample instead of 30 s gives 5.8 GB; with 4-bit model and smaller number types 4.8 GB. Target about 4.5 GB not yet reached; no setting judged by ear.
- 2026-12-29: Mouth step run without a graphics card for the first time (one short block, 1 pass, `harness/eval/cpu_mem.py lips`): finished; most held 5.19 GB, most asked 6.77 GB (PyTorch built for graphics cards already asks for 1.7 GB at start). The drawn faces look like the card's by my eye; the owner has not judged them. Held memory rises from 1.6 GB to 5.2 GB inside the drawing model. Times not usable (other checks ran alongside).
- 2026-12-29: Pair test unsealed: A = 1 pass, B = today; owner preferred B all three times, naming a chin fault. Three things differed (passes, paste, colour repair), so it does not show that 1 pass alone is worse. The owner also rejected two of the research points (post kinds: the writer already has eight; measuring posted videos: not needed now).
- 2026-12-29: Chin fault. Hiding 3 % more of the face bottom before drawing (paste area unchanged, 4 passes, bread line): the blob at frames 80 to 86 is gone and no new neck or collar fault is visible in the frames that differ most (my eye, one line, one face). Hiding 6 % more failed (grey patch on the neck: the hidden area reached the edge of the face picture). Owner's verdict pending (hidden-order pair sent).
- 2026-12-29: Chin pair, owner's answer: both look great; a very small chin jump remains, 'slight' in B (the fix) and 'a bit' in A (today). So the fix removes the blob but not the jump the owner still sees: no win by eye on that. It is now the default for the 512 model anyway (no harm seen; a 16-frame run with no settings redraws the strip below the old hidden area; saved per-person pieces are remade, key v2).
- 2026-12-29: Remaining small chin jump, not found yet. Ruled out: the filmed chin showing through the soft paste edge (new drawing covers its bottom edge fully in all 350 frames); block borders (jerk there 0.63 against 0.70 elsewhere). By landmarks the drawn chin jerks less than the filmed one (11 one-frame jerks against 33), and stills of the six worst moments show nothing wrong by my eye. Next: the owner names the second.
- 2026-12-29: Chin closed by the owner: no longer sees a jump; they think it was their own Adam's apple going far. No open chin fault.
- 2026-12-29: Voice memory on the processor, voice print only (`x_vector_only_mode`, the sample is not read as sound codes), one 8.5 s line, one seed: held 5.60 GB (today 6.94); with smaller weight types and 16-bit cache 5.31; with the 4-bit file as well 4.54 (the 4-bit file failed the word mark in doc 58). Words right in all four (the checker tripped on flour/flower only). Likeness score to the sample: today 0.88, print only 0.79, 0.78, 0.76, so the owner's ear decides (hidden-order clip sent). Peaks here are in units of 10^9 bytes, as in the earlier voice table.
- 2026-12-29: Voice ear test, unsealed: A = voice print only (5.60 GB), B = print only + 4-bit + smaller types + cache (4.54 GB), C = today (6.94 GB). The owner: all three sounded like them. One line, one seed. Not yet adopted: the 4-bit file failed the 30-take word mark before, so a word test comes first.
- 2026-12-29: Voice word test (`harness/eval/print_words.py`, 10 English lines x 3 seeds, graphics card, mark set before: 28 of 30). Today 28, voice print only 29, voice print only + 4-bit 30: all pass. Likeness score 0.78, 0.74, 0.72. The 4-bit file that failed before (25 of 30) passes without the sample codes. Not tested: Spanish, excited delivery, a longer ear test. Not switched on.
- 2026-12-29: First whole video with no graphics card (LS_CPU=1, one English line, 2.6 s, face all the time, light mouth setting): 3964 s, of which mouth 3782 s. Other tests ran beside it for part of the time, so the time is pessimistic. Peak per program (GB): voice server 7.33, voice script 3.61 (both at once: 10.9, the old order, before they took turns), word timing 3.52, mouth 5.88. Frames viewed beside the card version: same quality (different voice take, so no number compares them fairly). Rough estimate for 10 s of face: 4 hours. Voice splits tried: decoder in windows 6.98 GB (no gain), not streamed 9.19 GB (worse).
- 2026-12-29: Smaller voice model (0.6B Base q8, 1.99 GB download) with no graphics card, one line, peak GB: with the sample read 6.17, voice print only 4.67, plus smaller types and cache 4.36, against 4.54 for the 1.7B with the same tricks. Saves 0.2 GB, so no reason to change the voice the owner chose. With voice print only the weights are 1.18 GB of the peak (talker 0.82, decoder 0.25, encoder 0.07, speaker 0.05): most is working memory, and the program's log does not say where. Also: voice and word checker now take turns on the processor (voice_lines alone, 121 s): peak of the step 8.0 GB, before 10.9. So the word checker (3.6 GB) no longer sets the peak; replacing it would not lower it.
- 2026-12-29: Light voice (`VOICE_LIGHT=1`, off by default: voice print only, 4-bit file, smaller cache and weight types), picked as the app picks, graphics card. English hook with the excited sample: 12 of 12 takes right both ways, likeness about 0.86 today and 0.81 light. Spanish: 4 of 4 both ways, likeness 0.76 and 0.69, Spanish-from-Spain sounds 0.67 to 1.00 and 1.00, but the light takes are much slower (5.4 to 5.8 s against 3.5 to 4.7 s). Spanish has no 4-bit trained file: memory with no graphics card 6.19 GB today, 5.46 GB light. Blind clip of 4 sent to the owner; no verdict yet.
- 2026-12-29: Mouth memory, no graphics card. Failed: feeding the picture and attention layers 4 of the 16 frames at a time gave the same numbers but no saving (16-frame test 5.40 GB held, 5.19 before); not kept. Traced: one network call rises from 0.55 to 4.18 GB held, top in the widening (feed-forward) layers of the full-size blocks, in both the frame and the time halves. Running those layers 4096 points at a time: 3.49 GB, numbers within 2e-5, same time.
- 2026-12-29: Light voice, unsealed: the owner picked A and C ("probably"): A = English light, C = Spanish today. One line per language, weak. Light voice now on by default for English with no graphics card only; the card path and Spanish are unchanged.
- 2026-12-29: The owner: the light Spanish take (D) was not bad, only slow, and they would accept it to save memory. So the light voice is now on with no graphics card in both languages, and light Spanish is played up to 1.2 times faster, pitch kept: the four takes went from 5.4-5.8 s to 4.5-4.9 s. One faster line sent to the owner to check the speed.
- 2026-12-29: Mouth, whole step, 16-frame test with the widening layers 4096 points at a time: 4.51 GB held, 6.05 asked (before 5.19 to 5.40 and 6.77 to 6.93). Time estimate rechecked from the long run (3764 s, 66 frames, 57 s a frame): drawing 38, decoding 10.5, encoding the footage 5.3 s a frame. A 20 s video with 10 s of face, 3 passes: drawing 2.6 h, decoding 45 min, encoding 20 min, voice about 15 min: about 4 h; 4 passes about 5 h; 1 pass about 2 h (quality at 1 pass not settled). Captions, pictures and export take seconds. Short runs made alone show the same per-step times, so the long run was not much slowed by other tests.
- 2026-12-29: The owner on the sped-up light Spanish line (E): not loved, something "gassy" (their word). Speed-up removed (a likely cause, not shown: it was also a different take from D). Rule now, no graphics card: English light; Spanish light only on a machine with under 12 GB of memory, otherwise the full voice.
- 2026-12-29: Owner on the 1 pass clip (19 s, sent alone, not blind): "pretty good", would go with 1 pass; wants to see what 2 adds. No graphics card now draws in 1 pass; with the card nothing changed. One clip, one person: weak. Estimate for a 20 s video with no card at 1 pass: about 2 h.
- 2026-12-29: Owner on the 2 pass clip of the same line (not blind): worth it, "it fixes something on the lips that makes it better". No graphics card now draws in 2 passes (999, 500). Estimate for a 20 s video: about 3 h.
- 2026-12-29: Tiny picture decoder (TAESD, MIT, 10 MB; LS_TINY) tried on the 1 pass clip, graphics card, one clip: mouth crop differs from the normal decoder by 2.9 of 255 per pixel on average; lips slightly pinker in stills, owner: "digestible". A per-frame colour correction fitted outside the mouth did not help (3.1 of 255) and was removed. Time saved without a graphics card not yet measured; the video has not been judged yet. Three research notes on speed: docs/research/104a, 104b, 104c (no lighter model as good was found).
- 2026-12-29: OpenVINO 2026.4 on the processor (i7-10875H), one full-size call of the drawing network, fresh process each: app today 66 s / 3.5 GB; OpenVINO 16-bit file 53 s / 14.6 GB (same output); with NNCF 8-bit matrix weights 54 s / 13.0 GB (output differs more, 0.0084). On the built-in Intel UHD graphics the model crashed while loading (exit 139). Failed: 1.2 times faster for about 4 times the memory; the app is unchanged.
- 2026-12-29: Owner on the tiny-decoder 1 pass clip: teeth great, lips good, but the chin with slight stubble looks wrong; the sound stops and starts. Found: (1) 1 pass leaves pink blotches and a ragged chin edge, gone at 2 passes; (2) 2 and 4 passes wipe the stubble smooth (grain 1.18 against 1.76 real, frame-to-frame change 1.00 against 2.16); (3) the test clips had exact silence between sentences (the app's build.py already fills it with room noise; test clips skip that step). Trial: harness/eval/stubble_try.py lays the fine grain of the filmed chin, warped by smoothed optical flow, onto the drawn chin below the lip (grain 1.62, change 1.90). One clip, one face; the owner has not judged it yet; not in the app.
- 2026-12-29: Sound break-ins, cause found (owner heard them even after the first fill, so that fix is withdrawn): every sentence fades to near-silence at its edges and the room noise was only laid outside the sentences (also in the app's build.py). Fix in the app, harness/product/social/bed.py: the background takes its colour from the quietest real moments of the voice itself and tops up to that level wherever the voice is quieter. Test clip: quietest moment -60 to -42 dB (hiss -37), moments more than 6 dB under the hiss 25 to 0, colour of the filler matches the hiss. Nothing in it is specific to one voice. Owner's ear pending.
- 2026-12-29: Stored footage without a graphics card (16 frames, 2 passes, run twice): the second run reused the face points, both encoded pictures and the no-sound first answers (nothing made anew), and its faces equal the first run's (mean 0.001 of 255, largest 1). So the reuse works on the processor. The wall time (771 and 720 s) is not usable: other jobs ran alongside (decoding alone doubled). The saving for a second video stays an estimate, about 45 min on a 20 s video, and only for footage frames used before.
- 2026-12-29: Stubble step unchanged on 4 other people (full dark beard, grey beard, long hair, short beard; 4 s each, 2 passes; harness/product/stubble.py, harness/eval/faces_stubble.py). Grain below the lip, filmed / drawn / with step: 2.19/1.77/2.26, 4.03/3.47/4.18, 1.28/1.19/1.40, 2.79/1.75/2.74; frame-to-frame change likewise back to the filmed level. No squiggles seen in the stills, microphones by the mouth unharmed (my eye; owner's pending). Short clips, one per person: weak.
- 2026-12-29: OpenVINO second try, with the app's feed-forward-in-pieces kept in the converted model: peak 11.8 GB against the app's 3.5 GB, one call 67 s against 66 s (second try 95 s, other jobs ran alongside). Out: it cannot fit an 8 GB laptop. A Perplexity search found no published 2x for this model under 5 GB either; its suggestions (measure where the time goes, channels-last layout, real 8-bit math on the heaviest blocks) are next.
- 2026-12-29: Owner on the four other faces: beards and microphones great, but mouths twitch when nobody speaks. Found: in quiet stretches the drawing holds the mouth open with teeth showing and jitters; the man with the heavy moustache is a second case (his mouth barely opens even while speaking). Trial harness/product/rest_mouth.py (no redraw: in quiet stretches of 0.24 s or more, the nearest well-closed drawn mouth of the same clip, eased over 4 pictures): long-haired woman, mouth opening in the quiet part 5.9 to 0.9 %, short beard 10.5 to 3.0 % (both numbers came from a too-short window; re-measured over all silent pictures: long hair 6.7 to 1.3 % over 25 pictures, short beard 9.9 to 3.3 % over 5 pictures, weak), grey beard unchanged by eye (the number is unreliable under the moustache). Does not help the moustache case. Owner's eye pending; not in the app.
- 2026-12-29: Owner's product idea, not built: detect faulty moments automatically (mouth moving in silence, mouth not moving in speech, face lost) and let the edit cover them with a picture instead of redrawing.
- 2026-12-29: Where one drawing call goes on the processor (harness/eval/profile_cpu_unet.py, one call, 63 s): convolutions 29 %, matrix multiplications 42 %, attention 17 %, copies 4 %, unpacking the 8-bit weights 2 %. No single cheap part to remove: a 2x needs every heavy operation faster, or fewer calls. Next: reuse the voice's effect from pass 1 in pass 2 (test rules in doc 104b).
- 2026-12-29: Reusing the voice's effect from pass 1 in pass 2: measured before building (4 clips, 28 blocks, latent rows that are redrawn). Match between the two passes' effects 0.37 (0.14 to 0.60); even at the best scale 93 % of pass 2's effect is left unexplained. NEGATIVE, not built. (Measured on jobs without the example picture, see next line; the gap is far too large for that to change the answer, but it was not re-measured.)
- 2026-12-29: Owner rejected 3 of the 4 other-people clips (mouth area twitches and shifts) and the second version was worse. Cause under test: my hand-made jobs left out the app's open-mouth example picture (ref_map), so the model saw the mouth of the very frame it was redrawing. Measured on the clips the owner saw (harness/eval/mouth_stability.py): the drawn mouth opening follows the FILMED one at 0.32 in the one clip the owner liked against 0.47, 0.62, 0.54 in the others; rest_mouth.py raised mouth jitter in 3 of 4 (worst 2.80 to 4.18). WITHDRAWN: the resting-mouth trial and my statement that it worked.
- 2026-12-29: Four other faces redrawn with the app's open-mouth example picture (same clips, 2 passes). The drawn mouth follows the filmed one less: 0.33/0.47/0.62/0.54 to 0.15/0.18/0.44/0.36. NEW FAULT, seen in frame strips: the microphones in front of two mouths are rubbed out, because the model no longer sees the frame it redraws. The app uses that example picture, so any user with a mic, hair or a hand by the mouth has this fault today. Trial fix harness/product/occluders.py (MediaPipe selfie_multiclass, Apache-2.0, 16 MB, grown over same-colour neighbours; filmed pixels kept there): both mics back by eye; a mic buried in a dark beard at the side is not found. Owner's eye pending; not in the app.
- 2026-12-29: WITHDRAWN: the mouth jitter numbers from harness/eval/mouth_stability.py (including 2.80 to 4.18 for the resting mouth). Two videos differing in 0.004 % of pixels score 2.65 and 3.20: the noise is as large as the differences reported. The copy and silent-opening numbers are also unreliable where a microphone covers the lower lip (grey beard clip). The measure cannot yet see the twitching the owner sees; the owner's eye judges.
- 2026-12-29: Owner on before/now for three of the four faces: woman and short-beard man 'insanely better, I would post'; grey-bearded man (first in the video) still twitches at the mouth corners and near the nose. The keep-objects step is now in the app (lips.py calls occluders.py); on the owner's own footage it changes nothing (under 0.0001 % of pixels).
- 2026-12-29: Flicker map (harness/eval/flicker_map.py: back-and-forth change, drawn minus filmed, lined up alike) puts the grey-bearded man's excess at the mouth corners and under the nose, matching the owner's description. Trial harness/product/steady.py (neighbour pictures moved along optical flow, averaged only where they nearly agree): excess lower on all four (1.64/0.62/0.81/1.61 to 1.21/0.43/0.51/1.18), fine detail 6 to 10 % lower, lip movement 2 to 7 % lower. The excess measure favours smoothing by construction, so this is no evidence that it looks better; owner's eye pending.
- 2026-12-29: 2 against 4 passes on the four faces (example picture, same clips): flicker excess 1.64/0.62/0.81/1.61 at 2 passes, 1.86/0.44/0.84/2.18 at 4. More passes did NOT make the drawing steadier by this measure (one of four better, two worse, one equal). The smoothing trial on the 2-pass faces gave 1.21/0.43/0.51/1.18, but the measure favours smoothing by construction; the owner's eye has not judged either.
- 2026-12-29: Is the face finder swap of 27 December the cause of the twitching? No. harness/eval/finder_jitter.py on 34 clips (30 P40 windows and the four faces): back-and-forth movement of the mouth's place in the cut 1.60 with InsightFace, 1.54 with the free finder, shakier in 12 of 34. Places differ by 1.4 to 5 % of the eye distance. Next: the 30 P40 windows drawn with today's settings at 2 passes against the stored 20-pass runs (harness/eval/p40_now.py).
- 2026-12-29: Owner asked for a choice of face seconds (minimum 5) and for fixing one moment without redoing the rest. Built: story face_seconds (harness/product/social/facetime.py; word cards made from the spoken words where the face leaves early), fix.py (cover / redraw / show / undo, voice untouched), both in the AI connector (make_video face_seconds, fix_moment). Tried on copies of four finished videos (asked 5 s gave 5.4 to 5.7 s; cover and show restore the shots exactly; connector calls in dry mode). NOT yet tried: rendering a changed video, and a redraw end to end (graphics card busy). Owner has not seen either.
- 2026-12-29: Correction: the processor-only time table given in chat today (4 passes 3.9 h, 2 passes 2.3 h, 1 pass 1.6 h for 13 s of face) was the older estimate. The long run (57 s a frame at 3 passes) gives about 17 minutes of computing per second of face at 2 passes.
- 2026-12-29: The owner's complaint of more twitching holds on a larger sample. 30 held-out P40 windows (6 people) drawn with today's settings at 2 passes against the stored 20-pass runs they were liked at: flicker 0.30 to 0.40 (+0.11, 95 % +0.05 to +0.18, worse in 19 of 30; the mean rose for all 6 people), detail 3.27 to 3.50. Cause not yet separated: passes, or another of today's changes (8-bit weights, 16-bit picture decoder, chin fix, window shift, one-time example, few-pass solver). Face placement by the free finder was already ruled out. Running: the same clips at 4 and at 20 passes with today's other settings.
- 2026-12-29: Redraw of one moment tried end to end with a graphics card: 1.4 s of face replaced in 163 s, voice files untouched. Found and fixed: re-saving the patched clip darkened it by 1.3 of 255; now patched on the stored brightness and colour planes (0.06). Owner has not judged it. One clip: weak.
- 2026-12-30: Passes are the cause of the added twitching. The same 30 clips of 6 people, today's settings, only the passes changed, against the stored 20-pass runs: 2 passes flicker 0.30 to 0.40 (95 % of the change +0.05 to +0.18), 4 passes 0.30 to 0.31 (-0.05 to +0.08). So the smaller weights, decoder and other savings are not to blame on average. The switch to 2 passes without a graphics card was made on 29 December from one clip judged by the owner: too small a sample. WITHDRAWN: "four passes are not steadier than two" (29 December, four clips). Those four new faces do twitch at 4 passes too, so harder faces are a second, open problem. The queued 20-pass run was stopped as no longer needed. Running: 3 passes, and clean-ups without AI on the 2-pass clips; note that the flicker measure favours smoothing by construction, so the owner's eye must judge those.
- 2026-12-30: FAULT OF OURS, found and fixed. The chin fix of 29 December (hidden area 3 % lower, mask_low3.png) had a notch on each side at 60 % height; every drawing made with it at 512 px carries a small bright dot on each cheek, on all 6 people, at 2, 3 and 4 passes alike. Not in any run up to 28 December. Repaired mask (mask_low3b.png, 21 pixels differ): dots gone on all 6 at 2 and 4 passes. It was missed because the chin fix was checked on one face and only at the chin. New check for every change: harness/eval/whole_face.py. A second place, under the chin (the drawing's lower tip), is being checked in the finished picture.
- 2026-12-30: 3 passes (999, 500, 24) on the 30 clips: flicker 0.30 to 0.33 (95 % of the change -0.05 to +0.10), detail 3.46. Just misses the limit written beforehand (+0.08).
- 2026-12-30: Smoothing without AI (steady.py) on the 2-pass clips: flicker 0.40 to 0.22, detail 3.50 to 3.24 (20 passes: 0.30, 3.27); softening alone does little (0.39); all three clean-ups together 0.22 but detail 3.00. The measure favours smoothing by construction; blind pair against 4 passes being made from each person's most twitching clip. The test script now ignores faces the finder invents (it had picked a ghost face in some frames).
- 2026-12-30: Owner, order hidden, 2 passes + smoothing without AI against 4 passes, each of 6 people's most twitching 3 s clip: "literally no difference". They note that the footage was mostly not high quality, which makes judging harder; on the one good clip (the presenter) they saw none either. One rater, 6 clips, so "not told apart", not "equal". Smoothing is now in the app's paste step for drawings of 2 passes or fewer (LS_STEADY=0 turns it off), 0.15 s a picture on this laptop. Tried on a copy of a 317-frame 2-pass clip of the owner. Both arms of the pair also had the stubble step, which the app does not have yet. Next test: sharp full-size footage.
- 2026-12-30: Correction to the line on the pair test: the owner had noticed differences on this same footage in earlier rounds, so "no difference" counts for more than my remark about soft footage allowed.
- 2026-12-30: App. (1) It finds out by itself whether there is a graphics card (NVIDIA, 5.5 GB or more; TV_CARD_GB=0 pretends there is none), and the connector then says "about 4 hours" or "about 2 hours" instead of minutes. (2) Long drawings are saved block by block (product/progress.py): killed twice midway on the graphics card (once in the last pass, once while making the pictures) and started again, the result equals an uninterrupted run exactly (77 frames, largest difference 0). Not yet tried on the processor. (3) The stubble step is in the app. On the owner's clip it had printed creases of a filmed frown as thin lines on the drawn chin; it now leaves out whatever stands far above the skin's usual grain (grain filmed / drawn / before / now: owner 1.50/1.16/1.63/1.33, full beard 3.04/1.64/3.12/2.16).
- 2026-12-30: What smoothing does to sharpness, owner's clip, 80 frames: mouth 3.46 drawn, 3.28 smoothed (5 % less); filmed mouth 6.39. It runs on the drawn face before pasting, so nothing outside the pasted area passes through it; the rest of the picture has 21.0 against 21.3 in the footage, from saving the file again.
- 2026-12-30: Tiny picture decoder, colour repaired. On the owner's 17 s clip it alone made the lips pinker (lip colour 6.5 units off). Now 8 pictures per clip are made with both decoders, a straight-line colour correction is fitted on the mouth area and used on all: 1.2 off on pictures it was not fitted on. Then drawn on the owner and six other people: lips 0.9 to 2.2 off, back-and-forth change within 2 % of the normal decoder on all seven. My eye on stills: no difference; the owner's pending. On by default without a graphics card. A complete run without a card (voice included, nothing stored beforehand, started through run.py) follows.
- 2026-12-30: Owner on the full video at 2 passes with smoothing (59 % face): "I'd probably post it". Two remarks. (1) Odd intonation at the end: measured, the kept take of the last line ended at 1.06 of its middle pitch, four of the other five takes at 0.71 to 0.82; the pick by liveliness had favoured it. New rule, last line only: a told sentence must come to rest (ending.py, 0.92 or lower, threshold set by hand on this one line). In earlier videos 60 of 275 told lines stay high; most are in the middle, where it may be natural, so the rule leaves them. Not yet heard by the owner. (2) Cards on the owner's own blurred scene look great, but photos are wanted too: the connector now asks for photos in every video, tells the AI which photo stands behind which card, and leaves the last card on the blurred scene.
- 2026-12-30: Desk research on what to build into the app: doc 105. First a night that survives a restart (checked in the code: today a stopped video goes on only when somebody asks for its status), then adding a person without our hands, an evening draft, a window of its own, an installer. Instagram's page of 2 December 2026, read again: realistic AI content without its own label is kept out of recommendations; it does not say whether a line in the caption counts.
- 2026-12-30: Memory fault found and repaired. A run without a graphics card with 17 s of face reached 9.8 GB in the drawing step (stopped by me): the whole clip was held several times over (film, three versions of each face, results), so memory grew with every second of face. Now only one 512 px copy of each face stays, everything else passes a few pictures at a time (product/few_frames.py). Pictures: 77 frames, normal picture maker, difference 0; 440 frames, tiny one, at most 1 step of 255. With a card, loading built the model full size first: ordinary memory 6.36 GB before, 2.42 GB now, difference 0. Pasting: 120 pictures, difference 0, 1.38 GB before and 1.14 GB now, and no longer growing with whole film frames. A run without a card with 6 s of face, all memory added up every second (eval/mem_watch.py), is under way.
- 2026-12-30: Owner on the photos: "Me likey with the photos", with a choice for the user. Photos stay on by default, chosen by the user's own AI program; "no photos" can be said (no_photos). In the video the owner saw I had picked them by hand; the automatic way has not yet made a video the owner judged.
- 2026-12-30: Night guard, first part (connector/night.py): the time worked is kept over restarts, the time left comes from the pieces drawn on that computer, a video that was cut off goes on when the AI program opens, only stops without progress count as a fault, and a laptop without its charger gives a message. Tested with made-up numbers only, not yet by killing a real run. Going on by itself after a restart, without opening anything, needs an entry in Windows' start-up list and is not built.
- 2026-12-30: Voice step without a card, memory. In the 6 s test it held 5.99 GB (all programs added up): 0.6 GB was the word checker's code waiting, and the voice program grew from about 4.4 to 5.3 GB over 32 takes. Now the checker loads when it is needed and the voice program starts afresh after every four takes and for each line. Two lines, 16 takes, restart per line only: 5.64 GB at most (0.4 GB of it an unneeded library load, since repaired; the whole step was not measured again after that repair and the restart every four takes). The 6 takes with the same text and seed as before are the same sample for sample. Of the 4.62 GB the voice program holds after one take, 1.89 GB is the model file and about 0.1 GB program files, which Windows can drop; its own memory is 2.61 GB. Hiding the graphics card, a shorter sound limit and the program's memory-saver setting change nothing. My guess that graphics card parts take memory there was wrong.
- 2026-12-30: The app's times for changing a line or redrawing a moment now follow the computer: without a card about 31 minutes for one line and 49 for 2 s of redrawn face (estimates from 17 minutes per second of face), before always "a few minutes".
- 2026-12-30: First complete video without a graphics card through the app's own runner, photos on (picked by hand by me), 34.2 s long, 6.2 s of face: 4826 s (80 min) from start to finished file. Voice 493 s, word times 27, graphics 140, mouth 4053, pasting 82, export 22. Mouth step inside: drawing 3147 s (22 pieces, 2 passes), encoding the footage 726, decoding 59, pasting back into the 512 px faces 94. Pessimistic: my memory tests ran beside it at lowest priority for about 20 minutes. Most memory at one moment, all programs added up: 5.99 GB (voice, before its repair), 4.91 during the mouth step (its program 4.83), others under 3.7. The mouth step's own memory without droppable files: 2.25 GB at one moment of the drawing, peak not measured. A laptop with 8 GB was not tried. The checker flags pauses of up to 1.44 s inside lines (light voice) and the length (34 s). Next: shorter pauses, encoding step (12 minutes for 6 s of face).
- 2026-12-30: Owner on the video made without a graphics card (34 s, 6 s of face, 80 min): "Id post it". One rater, one video. Asked for dials for the voice (excitement, speed) like paid services have; research running (doc 106).
- 2026-12-30: Long pauses inside a line are now shortened by themselves (product/social/pauses.py, before the word times are used): over 0.6 s becomes 0.5 s, both cut edges at the quietest spot, a loud stretch is left alone, own recordings are not touched. The light voice had stops of up to 1.44 s; videos the owner liked have about 0.5. Tried on copies of six videos, 17 pauses; the lines listened to again by the word checker (8 of 14 so far) still have every word right, likeness score within 0.04, longest pause 0.48 to 0.56 s. The owner has not heard it.
- 2026-12-30: Normal and light videos now use 2 passes and smoothing with a graphics card too (they had 4 and 3); "best" keeps 4. Reason: the owner's blind pairs of six people ("literally no difference"; one rater, six short clips) and their question whether the middle version could use it. Smoothing is not put on 4 passes: those flicker no more than 20 passes did (0.31 against 0.30) and smoothing costs about 5 % of the mouth's sharpness. Time saved on a whole video not measured yet.
- 2026-12-30: Trial 49, a real excited recording (17 s) as the sample instead of the lively one, 30 takes each. The owner, after the blind clip: "this sounds excited, and it sounds like my voice", and that the real issue had been the material: the right emotion was never recorded. They named no letters, so the pair by pair rule is NOT answered. Numbers: words right 21 of 30 against 23; middle pitch 128 against 111 Hz; pace 194 against 196 words a minute; pitch span the same (6.1, 6.2). The likeness score fell from 0.81 to 0.62, which FAILS the rule written before (at most 0.05 lower); the check compares every take with one calm recording of the person, so it is a bad judge of another mood. Built: `opening_sample` in the story, used for the opening line only and compared with itself. A finished video follows.
- 2026-12-30: Correction to the line on long pauses: all 11 lines listened to again were right except one Spanish line, where the word checker flips the last letter on tiny shifts although the cut lies in deep silence (18 pauses on six videos).
- 2026-12-30: Stored parts of a person without a graphics card, 24 pictures, 2 passes: 753 s with the store, 900 s without (other jobs ran beside both). Nearly all the gain is preparing the footage (30 against 146 s); drawing took 608 against 651 s. The stored first-pass answers were not used in so short a clip, so what they save is still not measured.
- 2026-12-30: Why the excited takes scored low on likeness: the yardstick, not the voice. 10 takes per arm against four recordings of the person: excited takes 0.79 against the excited recording and 0.59 to 0.63 against the calm ones; lively takes 0.77 to 0.80 against the calm ones and 0.57 against the excited one. So each copy is as close to its own recording as the other is. Found after the run, so it explains the failed number rule but does not turn it into a pass. The app now compares an excited line with the excited recording.
- 2026-12-30: First finished video with the excited recording for the opening line only (the mall story, 29.1 s, 17 s of face, 2 passes and smoothing, graphics card): 654 s although only one line was spoken anew (voice 89 s, lips 401, pasting 224 partly beside it, graphics 79, export 29; page screenshots ran beside it for a minute or two). Two old pauses in other lines were shortened too, so it differs from the earlier version in more than the opening. The owner has not heard it yet.
- 2026-12-30: The mall video with the excited opening line: the owner's mother and brother "said it's my voice, and it sounded good excited"; the owner: "some weird intonations but highkey super strong already so i'm not worried". Three listeners who know the person, one video, not blind, and the question whether the step from the first to the second line sounds natural was not answered in so many words. The app now uses a person's excited recording for the opening line by itself when they have given one (English only so far). Open: odd intonations here and there.
- 2026-12-30: Five clips of 6.6 s of other people with the app's recipe of today (2 passes, smoothing, grain; harness/eval/people_clips.py), each with their own voice from another moment of their own film, for a private page preview. FAILED: a microphone on a bar in front of the cheek (one woman) disappears and comes back from picture to picture, so that clip was dropped. The other four look right to me on stills; the owner has not judged them. Open fault for the app: a thing close to the mouth must be noticed when the film is handed in. These people have not been asked, so the clips stay private.

## 30 December 2026, evening: the app, clicked from start to end
- The app (`harness/product/app`) was used only by pressing its buttons, with a pretend camera and with films from a phone and from a stranger speaking Spanish (kept private).
- Three videos came out: two in English at the middle weight (582 s and 610 s of work; the app had promised 9 and 10 minutes) and one in Spanish at the lightest weight (271 s; promised 4 minutes).
- What broke and was repaired: the graphics driver crashed once because the card was full, and the voice engine it left behind kept 2.5 GB, so the next try had no room. Now everything a run has started is closed with it, and a crash gets one more try, one step at a time. The retry was seen working on a forced crash the same evening.
- The voice check for English compared every new person with the owner's voice instead of with their own. Repaired.
- Openverse allows 10 photo searches a day without an account, and the search of Wikimedia Commons is often "too busy". Without photos the lightest video is mostly word cards. This is the weakest part of the app now.
- The small local writer (Qwen3.5-4B) makes a usable rough draft but invents things and makes grammar slips, more so in Spanish.
- One person, one stranger, one laptop: this shows that the flow works, not how good it looks for others.

## 30 December 2026, evening: trying to break the app
We attacked the app like a clumsy or nasty user would: 156 checks, about ten faults, all repaired. The best find was hidden: for half a minute per video, small helper programs reserved 7.4 GB of memory they never used, and Windows took it from the disk. On a small or full laptop that would have killed the video. One line repaired it: 0.5 GB, same result.
We also stopped making clips of strangers, even for our own tests. Their films are free to use, but they never agreed to talk with our words. From now on: only people who said yes. (Changed the same evening: the owner wants examples with different faces, real ones if possible, invented ones if they look and sound good.)

## 30 December 2026, night: a video called finished with rubbish over the mouth
- We made a full video through the app with the graphics card switched off, on a laptop that has one. The app said "finished". The mouth was covered with noise. Nothing had noticed, because no check looked at the drawn mouth.
- Cause: to save time, answers that do not depend on the words are kept per person. They had been worked out on the card. The same seed gives completely different starting noise on the processor (likeness -0.005), so the kept answers did not fit. A computer that never had a card would not have met this; one whose card comes and goes would.
- Repair: kept answers are now marked with where they were made. A new check looks at every drawn picture: fine detail around the mouth was 41 in the ruined run and at most 4.5 in 69 others; the limit is 12. A ruined clip is refused, the kept answers are thrown away and the clip is drawn again.
- The time of that run (19 minutes) does not count: part of the work came from the wrong kept answers.
- Photo search: during our tests Wikimedia stopped answering us and the other library's ten searches a day were used up. The app hung for minutes; now it gives up after seconds and uses the other library. Photos stay the weakest part.

## 30 December 2026, late: photos that fit

The app now has its own list of 540,000 free photos and looks at them before it chooses. It knows what the video is about, understands Spanish, and gives a photo to every card, also to those that stand in for the face. Found on the way: another agent's phone number on a "sold" sign (such signs are out of the list), 45 seconds of waiting when the search helper had died, a second video refused because Windows borrows 3 GB of disk while the first is made, and a video that would have failed after a power cut during the photos. All repaired and kept as tests (p95). A video made without a graphics card came out clean: about 26 minutes for 17 seconds. Later the same night: pressing Make before the photos were there gave a video without them (now it waits); one damaged file of an old video stopped every new one (repaired); a nearly black photo is refused; a video whose programs were killed during the photos and again later went on by itself.

The owner saw the video made without a graphics card (26 minutes, the sum of two goes) and called it really good for that time. The owner also saw a photo that did not fit and asked for a way to change it. Built: in a finished video every photo can be tapped and replaced by another, by one's own, or by none, several at once. Only the editing runs again: 53 seconds on this laptop, voice and mouth files unchanged. The version before comes back with one tap.

Stronger editing, first trial (doc 108). The owner thinks editing can matter most and gave an example: while the person speaks of an email, one sees it being typed. Built four acted scenes (`scenes.js`): an email typed letter by letter with the spoken words and sent, a phone on which minutes pass until a message arrives, an advert whose price falls, a call that is answered. Two of them stand above the talking face. One text, one voice, one set of mouth movements, two edits: today's automatic one and the acted one. The acted one was arranged by hand; nothing plans such scenes by itself yet. It takes 42 s to edit on this laptop, but shows 10.6 s of face instead of 8.3 s, which costs more on a computer without a graphics card. Not judged yet. Found on the way and repaired: a two-word last sentence made the whole video fail (about one second of voice is too short to tell whose it is), and the photo helper was not given a second chance while a video was starting.

The owner found that the app mixed Spanish and English and lacked detail. Cause: it took the language of the browser, and its name and the messages from Windows were always English. Now everything follows the language the person's videos are in, or the one chosen at the top. The list of videos shows the whole first sentence, date, length and weight. A message after a failed video told people to ask their AI, which app users do not have: corrected.

One test run failed and the next one passed. Repeating the same clicks showed why: a video's status file could be read in the moment it was being written, looked damaged, and the waiting video could be started twice or deleted (24 of 129 tries). Status files are now written whole or not at all and only one start happens at a time: 0 of 121 tries. The check is now a permanent one.

The owner likes the stronger editing (B) and finds the mouth with four passes slightly better than with two (one pair, labels known). Measured: acted scenes cost no extra editing time; only the face shown below a scene costs, and only much without a graphics card. HeyGen looked at as a guest: words first, film second; hear the voice before making. Notes in doc 109. Found: a test film with black bars at the side left a thin black strip in the videos; repaired in the two review videos, not yet in the app.

The owner chose the stronger editing and asked for the strongest that keeps people watching, with most of the video without the face (that is also what saves computing). Built (`act.py`, `shots.py`, `scenes.js`): the app reads the words by plain rules, English and Spanish, and acts out what it recognises: an email or search being typed, a chat, a message after a wait, a call, days crossed off, a clock, a price tag, a falling advert, a list ticked or crossed out, a newspaper with a marker, a note. Where nothing can be acted it shows a full photo. The face comes a step closer on the word that turns the story, at most three times. No new model, no graphics card needed for it. Nothing is invented: the text on screen is the spoken text, a caller without a name is "Unknown number". 65 checks: single sentences, traps ("a street called Baker Street" is no call), whole scripts and nonsense texts. A side find: "four hundred thousand" was read as 400; repaired.

HeyGen's guided way has three steps: look, script, and one more; one big live picture on the left, one button. Our films with black strips at the sides are now cut before anything else. The app measures the computer once and then learns from its own finished videos how long things really take; without a graphics card the lightest weight is chosen first, nothing is locked.

First two videos planned entirely by the app, the owner's face and voice, middle weight, graphics card: Spanish 476 s of work for 21 s of video (promised 420), English 517 s (promised 480), both while tests ran beside them. Looking at them ourselves found five faults, all repaired: a line that began with 0.66 s of silence (1.4 s pause after the opening, now 0.9 s), a newspaper without a photo, a clock that stood at zero for two seconds, a card sliding over the captions, and "this one was free" shown as a camera (now $29 is struck through and FREE appears). One empty voice take had stopped a video; it now counts as a bad take. Sent to the owner; verdict open.

The owner would post both videos. Lips and small sounds are good, the stories we wrote are bad, the voice sometimes misses which word matters, there is a little too much typing. New rule from the owner: how long the face opens the video depends on its length (second 2 to 3 in a short one, 5 or later in a long one). Next: the owner tries the real app.

**31 December, the real app from start to finish.** We typed a new story (69 words) into the real app and pressed the same buttons a person would. The video took 404 seconds; the app had promised 480. Faults found and fixed on the way: a message cut in half, a call the speaker makes shown as an incoming one, an empty screen for three seconds before an email, a picture search of more than a minute (17 seconds for a shorter story now; longer ones still take over 30). Changing a picture afterwards works with a searched and with an uploaded one, and took 62 seconds. The search offered a clock with a swastika whose description did not mention it; the model that looks at photos now rejects such pictures (.110 against at most .068 for 149 others, one example only). Limit: only photo scenes can be changed afterwards, not the acted ones.

## 31 December 2026, night: the owner used the app

- **The picture search did not let you type.** One line of code threw away every key except Enter. The test robot had pasted text instead of typing it, so every test passed. The robot now presses real keys.
- **Change page rebuilt:** type straight into the sentences, tap any scene (also a chat or your face) to put a picture there, then one button makes all changes. A real run of three changes took 5 minutes.
- **A second bug found on the way:** a chosen picture landed on another scene when its sentence also got new words. Fixed, with a check.
- **The text for the post contained picture ID codes and our own notes.** Removed.
- **New:** name the file, choose the folder, the Windows share window (mail, phone), buttons that save the video, copy the text and open TikTok, Instagram, YouTube or LinkedIn. Posting by program needs each platform's approval, so it waits (doc 93e).
- **Voice:** our own stress measure passes its first test (doc 110).
- **Disk:** our work folder had grown to 273 GB, mostly leftovers. A finished video now removes its own drawing leftovers and keeps only the last three older versions.

## 31 December 2026, later: the owner's second round on the app

- **Change folder "did nothing".** The Windows folder window opened behind the app, four times over. It now opens on top, only once. Checked with the real window on the real app. My earlier test had swapped the window for a fixed answer, so it could not see this.
- **Posting buttons removed.** The owner did not like them.
- **Look:** pill shapes replaced by one small corner; choices in one bar; the finished-video page in three blocks. A chosen speed now shows (it was remembered but hidden).
- **Email when a video is ready:** new, from the person's own address to themselves with an app password (Gmail, iCloud, Yahoo), locked to the Windows account. Films under 18 MB are attached. Tested with a pretend post office only: no real letter has been sent.
- **Found by the second agent before publishing:** a password with a letter like ñ came back inside an error text. Refused now, and no error text is passed on.
- **Not tested:** the Windows Share window (needs the app in front on the owner's screen).
- **Disk:** about 130 GB removed (old raw drawings, unused training steps, the dropped outfit swap, voice models that lost, LatentSync 1.5 and its setup, leftovers). Kept: the last three days of raw drawings, every training step a result points to, the scoring models, finished videos, recordings.

## 31 December 2026, night: can the voice stress the right word?

- Making many tries and keeping one does not work when the rule is "the named word stands out most".
- Commas around the word help most (not enough by the rule set beforehand); together with keeping the best of 4 the measure gets close to an actor. Whether it sounds right is for the owner's ear: a 23-second blind test.
- **Owner's ear (3 blind pairs):** one for the new way, one for the normal try, one tie; one new take sounded weird. Not adopted. My score rose but the ear did not follow.

## 31 December 2026, night: hear a line three ways and pick

- Built into the change screen, because no score picks the right stress (doc 110): tap "Say it another way", hear how it is now and three new versions, pick one, and only then is the video remade, for that line only.
- Checked with the real voice on a copy of one video: three versions in about 30 s; rebuilt with the picked one in about 3.5 minutes; the sound in the video is the picked file.
- Found and fixed on the way: "Make this change" failed if the video was still loading in the page (Windows will not move an open file); a crashed voice step left the voice program holding the graphics card; one unexplained crash of the voice step (retried once now).

## 2026-12-31, example videos for the website

Eight examples rendered in the owner's own face and voice. First batch had blank scenes because the queue script skipped the picture step (my mistake). Second batch showed an "11" on the English word "once": fixed. Automatic pictures are still the weak part: some are off-topic (a page of text, a child for "surprised me") and were swapped by hand.

## 2026-12-31, why the automatic pictures miss

Measured the three steps (search words, search, choice). Two clear faults: many candidates are never looked at, and black and white photos or strangers' portraits get through. Fixing both looked good on 16 sentences and did nothing on 40 new ones, so the change was taken out again. The free photo list is the limit more than the choosing is. Test set and script stay (`harness/eval/p97_pictures.py`), doc 111.

## 2026-12-31, a stock library for the pictures

The owner made a free Pixabay key. On the same 40 sentences its photos were wrong half as often (3 against 7) and good a little more often (20 against 17). That is short of the rule set before the run, so it is the owner's call.

## 2026-12-31: the engine on Linux, before renting anything
Tried in the laptop's own Linux (WSL) with the same graphics card. The voice and the mouth drawing both run; speed is about the same and the pictures look the same. The rest of the engine (pasting, pictures, captions, writer, the link to the website) is not ported yet. Details: docs/research/112-cloud-engine.md.

## 2027-01-01: the engine on Linux, driven by the website, with storage
The owner asked for a proper place to keep people's things instead of the laptop. Done: the website's screens drive the real engine; the whole engine now runs on Linux; a storage tool saves and deletes people and videos. Two of my own mistakes on the way: the first test film had no sound (the screens said so correctly), and I first saved a finished video before its state said "finished". A real fault found: the voice checker needed the first user's own recording, so it would have failed for anyone else. Nothing was rented, no account was made.
