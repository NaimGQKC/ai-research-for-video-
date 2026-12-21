# E3 - Perception science of lips (literature, 2026-12-21)

Tags: [read page] = I opened the document or fetched page and read the passage; [abstract only] = abstract, search snippet or fetch summary only, full text not read; [inference] = my reasoning, not a source claim. "Not found" = searched, nothing reliable. No numbers invented. Sign convention for BT.1359: positive = sound early (audio leads video).

## 1. Audio-visual timing: is a constant +40 ms visible?

- ITU-R BT.1359-1 (1998): detectability thresholds about +45 ms to -125 ms, acceptability about +90 ms to -185 ms on average; tests from Japan, Switzerland, Australia; recommended studio-to-air tolerance +25/-100 ms. [read page, ITU PDF]
- Its test conditions: double-stimulus impairment scale, real tube-camera video of a female newsreader, at least 15 assessors, expert and non-expert, sessions under 30 min, offsets from -200 to +300 ms. [read page] So the numbers come from real faces, not generated ones, and from average observers, not the most sensitive.
- The same document describes a "plateau of undetectability" around zero (Figure 2). [read page]
- Venezia et al. 2016 review: speech is judged synchronous over roughly 50 ms audio-lead to about 200 ms video-lead; window favours video-lead. Natural recordings themselves align between about 20 ms audio-lead and 70 ms video-lead (Schwartz & Savariaux 2014). Dixon & Spitz 1980: detection thresholds 258 ms for speech vs 131 ms for a hammer clip. [read page]
- Grant et al. 2004, quoted in Tinwell 2015: detected when audio led by only 50 ms; audio had to lag about 220 ms. [read page, secondary quote]
- Speech vs non-speech: Vatakis & Spence 2006 found finer timing discrimination for speech than music, but the Dixon & Spitz figure above says non-speech (hammer) is more sensitive; results depend on stimulus. Conrey & Pisoni 2006: synchrony-window width relates to speech perception ability; about 150 ms window for words (via a secondary summary). [abstract only]
- Synthetic faces: Tinwell, Grimshaw, Abdel Nabi 2015 (N = 113, 4-s clip of one sentence, a human vs a game character, offsets only 0, +-200, +-400 ms). Uncanniness rose with asynchrony; audio-before-video was worse at 200 ms; no human-vs-character interaction (p = .90), meaning the asynchrony penalty looked the same for real and synthetic. [read page] No offsets below 200 ms were tested, so a synthetic-face threshold under 200 ms is not found. Also one stimulus, male students only, not a controlled threshold study.

Verdict [inference]: a constant 40 ms is inside natural variation (-20 to +70 ms) and just under BT.1359's strictest detectability limit if the error is "sound early", well inside it if "sound late". The sign of our SyncNet "+1 frame" is not stated here; check it, and if audio is early shifting the audio 40 ms later is free. Treat as low priority for visibility. I did not find evidence that SyncNet itself has a systematic offset bias.

## 2. Which visual features viewers use

- Aldeneh et al. (Apple, ICASSP 2023): viewers consistently preferred over-articulated lip motion to under-articulated, across speakers and for landmarks and photoreal video. [abstract only] The rater count was not on the page I fetched. Directly relevant: our mouths that rarely close are under-articulated.
- Websdale, Taylor, Milner (UEA, IEEE Trans. Multimedia 2021/22): poor facial animation is "particularly evident" for bilabials /b p m/, which need full closure; they added loss terms for closures and report improved closures in subjective tests. [abstract only] This is the same idea as our planned bilabial-weighted loss; they did not publish a detection threshold I could find.
- Bilabial visibility: one paper on the McGurk illusion ranks bilabials among highly visually discernible consonants; mismatches are strongest when audio is bilabial and video is not. Another argues lip closure also helps predict when sound arrives. [abstract only; snippets]
- /p b m/ look nearly identical to each other (full closure at same place; only voicing differs, invisible): LipNet analysis and Fernandez-Lopez & Sukno. [abstract only]
- Teeth and tongue: teeth help tell jaw-position contrasts (1995 ICPhS snippet); FLAME-type models lack teeth and tongue, which hurts /f v s z/ (2025 arXiv snippet); modern synthetic-face teeth realism studies: not found. [abstract only]
- Detection threshold for a missing B/P/M closure (how many missed closures before viewers notice): not found.
- Dubbing literature: bilabials flagged as key for lip synchrony (Fodor 1976, Chaume 2012 cited second-hand); one Lithuanian dub study found only 19% of source bilabials were visually prominent; a Spanish thesis snippet says Spanish dubbing audiences tolerate dyschronies. [abstract only; weak]

## 3. Spanish vs English

- Viseme inventory: Fernandez-Lopez & Sukno (2017, AV@CAR, 20 speakers) derive an optimal Spanish set of 20 visemes; recogniser gets about 58% of visemes right in continuous speech. [abstract only] Amazon Polly's Mexican-Spanish table merges /b p m/ into one viseme but gives the approximant [b] its own. [abstract only, product doc]
- B/V merge: /b/ and /v/ are one phoneme in Spanish (not a visible contrast, unlike English /v/ with lip-teeth contact). [abstract only, via Wikipedia lip-reading article]
- Important phonetic fact [abstract only]: Spanish intervocalic /b d g/ are spirantised to approximants [b d g] (undershoot, stress, speaking rate); lenition is stronger in spontaneous than read speech (heritage-speaker study, Rao 2014). So partial lip closure for /b/ between vowels is normal Spanish, not a defect. [inference] Our measured 7% (Spanish) vs 42% (English) closure rate may be partly real speech, not only model failure. /p/ and /m/ should still close; the metric should be split by phoneme and position.
- Frequency of /p b m/ per second in Spanish vs English: not found on a comparable basis. Guirao & Garcia Jurado (1990) have the table but my search returned fragments only; do not cite numbers.
- Rhythm and jaw: Spanish is conventionally syllable-timed; a Salvadoran Spanish video study found weak links between stress and jaw displacement, strong with duration and F1 (few speakers). [abstract only] Natural mouth-opening area and the sound envelope both modulate at 2-7 Hz in two languages (English, French) (Chandrasekaran 2009); the claimed 100-300 ms mouth lead is disputed by Schwartz & Savariaux 2014 (40 ms audio-lead to 200 ms audio-lag). [abstract only]
- Spanish vowel rounding / jaw data and any Spanish-vs-English visible articulation comparison: not found.

## 4. What makes synthetic mouths look wrong

- Lower face drives the uncanny effect in realistic characters; lip-sync error is a documented trigger; exaggerated mouth movement raised uncanniness for happy faces (Tinwell et al. 2011, 2015). [abstract only; the 2015 paper read]
- THEval (2025, 17 talking-head models, 5,011 videos, 3,519 pairwise human ratings, question "which one looks more realistic"): SyncNet-style LSE-C and LSE-D correlated weakly and non-significantly with human ratings (rho -0.16 and -0.27, p .53 and .30); its 8-metric composite (includes mouth quality, lip dynamics, silent-lip stability, lip-sync) reached rho 0.87. [read page] Participant count not reported. A separate search summary claimed Wav2Lip tops SyncNet metrics but is rarely chosen by users; the page I read did not show that, so treat it as unconfirmed. This supports our finding that tight paste looks better yet scores lower on SyncNet. [inference]
- Temporal smoothness: a 2022 paper defines motion jitter in talking faces and proposes a stability index (no standard metric existed); viewers are sensitive to small timing changes in facial trajectories; small noise made eyes look more natural. [abstract only] A twitch-vs-micro-motion perceptual threshold for lips: not found.
- Mouth opening vs loudness: lip and jaw opening grow with loudness; mouth area tracks the audio envelope; correlation with raw intensity is weaker (Spanish jaw study). [abstract only]
- Resting posture (slightly open vs closed), coarticulation as a perceptual factor, teeth shading in the oral cavity: no study found. THEval's "silent lip stability" metric is the nearest.

## 5. Lip-reading as a judge

- Human lip-reading of synthetic heads: a Sheffield viseme-driven head beat audio alone at the lowest SNR but real video scored slightly higher, naturalness 3.5/5 (16 raters); an older study found real image sequences read better than synthetic; a 2024 study says deep-network faces gave about half the in-noise benefit of real talkers. [abstract only] Normal-hearing adults read only about 10-21% of sentence words (large spread), so naive raters make a poor lip-reading instrument. [abstract only]
- Automatic proxy judges:
  - Auto-AVSR (github mpc001/auto_avsr): code Apache-2.0; pretrained models "may have their own licenses... derived from the dataset"; visual-only LRS3 WER 20.3% (250M-param model) in that README. [read page]
  - Multilingual VSR repo (mpc001/Visual_Speech_Recognition_for_Multiple_Languages): English visual-only 19.1% WER (891 MB) or 32.3% (186 MB); Spanish visual-only 186 MB, WER 44.5% on CMU-MOSEAS with its own language model; supports CPU (gpu_idx=-1); needs Python 3.8; code limited to non-commercial/benchmarking use. [read page] Fine for research, not for a product.
  - AV-HuBERT: custom Meta licence in the official repo (a Hugging Face mirror says Apache-2.0; conflicts); LRS3 data is CC BY-NC-ND. [abstract only]
  - Wang et al. 2023 already use a lip-reading model's WER to score talking faces. [abstract only]
  - Fit on 8 GB: model sizes of 0.2-1.5 GB make it very likely; memory use not stated in sources. [inference]

## 6. Designing a test for about 5 non-expert raters

- BT.1359 Appendix 2: at least 15 assessors, under 30 min, several announcers; BT.500 about 15; P.913 about 24; P.910 pair comparison: all pairs, random order, shown twice with left/right swapped. [read page for BT.1359; abstract only for the others] Five raters is under every standard, so no claim can be "standard-grade"; say so in the report.
- Practice in talking-face papers: 1-5 MOS (SyncTalk, 19 min), 20-30 raters in A/B (VividTalk, CorrTalk, ScanTalk). THEval asked only "which looks more realistic" in pairs. [abstract only]
- Stimulus length: 3-4 s clips (Tinwell used 4 s). [read page]
- Recommended for us [inference]: forced-choice pairs, same audio and same face, position randomised, each pair shown twice with sides swapped (gives test-retest and position-bias numbers); one question per block (realism; sync; "would you post this"); at least 30 pairs per condition pooled over raters (project rule), report per-rater agreement.
- Known biases [inference, standard psychophysics]: left/right and first/second position bias; fatigue after about 20-30 min; rater knowing which is "AI"; being primed by the question word ("fake"); familiarity with the face; headphones vs speakers; audio quality leaking into video judgments; mouth-only crops hiding context.

## Which flaws matter most to viewers (ranked)

1. Blurry or smeared mouth texture. Evidence: strong in our own blind picks (project); literature weak (THEval has a mouth-quality metric; no controlled study).
2. Under-articulation, mouth rarely closing on /p b m/ (outside Spanish [b]). Evidence: moderate (Aldeneh, Websdale), no threshold, no controlled detectability test.
3. Gross sync error over about 100-150 ms, especially audio early. Evidence: strong (BT.1359, Tinwell), but not our case.
4. Mouth jitter and twitch. Evidence: weak-moderate and indirect.
5. Teeth/tongue appearance. Evidence: weak, snippets only.
6. Opening amplitude vs loudness, resting posture, coarticulation. Evidence: weak or not found.
7. Constant +40 ms. Evidence: strong that it is near or below detection (BT.1359, Schwartz & Savariaux); not a priority.

## Experiments this suggests (cheap pass rules)

1. Offset sweep: one real clip, audio shifted -80, -40, 0, +40, +80, +120 ms, pair vs 0 ms, "which is in sync", 30 trials. Pass (ignore the 40 ms): picks 0 ms at most 60% (chance 50%).
2. Closure detectability: take a clean clip, replace frames at B/P/M closures with frames 3 later (lips open) vs original; "which looks more real". Pass (closure matters): original chosen at least 70% of 30 trials; if not, drop closure as a goal.
3. Closure by phoneme class: split the closure metric into /p/, /m/, word-initial /b/, intervocalic /b/ on real EN and ES video (needs real Spanish footage, already requested). Pass: real Spanish /p/ and /m/ close at least 80% while intervocalic /b/ is low, which confirms the metric was mixing in normal Spanish lenition.
4. Amplitude gain: scale mouth-opening 0.85, 1.0, 1.15 (landmark or paste-level), pairs vs 1.0. Pass: 1.15 chosen at least 65% (matches Aldeneh); else leave alone.
5. VSR proxy: run visual-only VSR (English and Spanish) on real vs our clips for the same sentences. Pass: WER order agrees with human blind order in at least 70% of pairs; else do not use as judge.
6. Temporal smoothing of the pasted mouth (light low-pass) vs raw. Pass: smoothed chosen at least 65%, or equal with fewer twitches in the jitter measure.
7. Rater pilot: 20 repeated pairs with swapped sides. Pass: repeat agreement at least 80% and side bias under 10 points; otherwise results from that rater are discarded.
8. Resting mouth: silent segments, mouth closed vs slightly open (as in the real clip) vs ours. Pass: either variant chosen over ours at least 65%, which would justify a silence-handling fix.
