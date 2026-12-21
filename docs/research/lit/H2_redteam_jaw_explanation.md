# H2 - Red team: the "jaw" explanation of the tight-paste sync loss

2026-12-21 (night). Tags: **[run]** = I recomputed it on CPU from existing files; **[read]** = from code or docs; **[inference]** = my reasoning. No GPU, generation or SyncNet scoring. Besides CSV/JSON I decoded existing video and audio (frame and audio comparisons) and loaded one landmark cache on CPU.

Claim attacked: *"In dubbing, a tight mouth paste loses SyncNet confidence because the jaw left from the source footage does not move with the new words; the generated jaw recovers 83% of it."*

## Verdict: WEAK as a causal claim

- **Supported (this man, this metric):** tight paste scores lower than the usual paste when words and footage do not match.
- **Weak:** "because the jaw does not *move* with the words". No finished test changes jaw motion alone.
- **Correct but narrow:** "83%" comes from one 3 s window and 24 sentences.

## 1. Recomputation [run]

No arithmetic errors found. All means for P13, P16, P17, P19 and P20 reproduce. Rows match by sentence id. No NaN, missing or duplicate rows.

| quantity | value (95% over items) |
|---|---|
| P13 gap, usual minus tight m7 | 1.28 [1.17, 1.39] (driver file) |
| P17 gap, own words | 0.11 [-0.03, 0.24] |
| P20 gap, own voice, wrong words | 1.42 [1.18, 1.66] |
| P20 gap minus P17 gap, paired by audio window | 1.31 [1.05, 1.60] |
| P19 recovery, jaw / cheek (LSE-C) | 0.83 [0.78, 0.87] / 0.21 [0.15, 0.27] |
| P19 recovery, jaw / cheek (LSE-D) | 0.74 / 0.32 |

**P17 versus P20 is the best comparison in the set.** They use the same 20 audio windows and the same 20 video windows, shifted by two windows within each clip (`p17_items_*.tsv`, `p20_items_*.tsv`), so footage and audio are balanced. All four clips show it: P20 gaps 1.08 to 1.73, P17 gaps -0.02 to 0.31. The "different windows and audio" objection applies to either of them versus P13, not to each other. The P17 audio does match its frames (lag 16 ms or less) [run].

**Independence is much lower than the counts suggest.**

- P13 "stock" and "driver" are one footage: per-sentence r = 0.98. One run.
- P13 and P19 use video frames 0-74 only (`run_p13.sh`, `run_p19.sh`: no `--start`). Every tight clip has identical pixels outside the mouth. Video-side n = 1. The intervals cover audio variation only.
- P19 is not a replication of P13: same video, 24 shared sentences, per-sentence gap r = 0.93.
- Window matters: P16 window means are 1.39, 1.05, 0.90, 1.16. Their SD (0.21) exceeds what sentence noise alone predicts (0.13), so one-window intervals are too narrow.
- P17/P20: 20 contiguous windows, 4 clips, about one minute, one man. The clips are not frame duplicates [run].

**Rules broken** (`docs/RESEARCH_RULES.md`): rule 3 asks for 30 items or a "weak" label; P19, P21 and P22 use 24, P17/P20 20, P16 10. Rule 9 (unvalidated metric) and rule 16 (one face) apply to all. I saw no journal note of a rule-17 audit for P19 or P20.

**Small item:** `run_p17.sh:15` scores `src_*.mp4`, but I found no script in `harness/` that creates them. They carry 48 kHz AAC and 75 frames; pastes carry 16 kHz AAC and mostly 74-75. The "source ceiling" (6.35) is not matched or reproducible from the repo. No G result depends on it.

## 2. A finding that weakens "sync": part of the gap is not a better match [run]

LSE-C = median distance over shifts minus minimum distance (`SyncNetInstance.py:139-144`). So the gap splits into a **trough part** (LSE-D: match at the best shift) and a **plateau part** (distance to mistimed audio).

| comparison | C gap | trough | plateau |
|---|---|---|---|
| P13 usual vs m7 | 1.28 | 0.78 | 0.50 [0.42, 0.58] |
| P16 frozen | 0.78 | 0.30 | 0.48 |
| P17 own words | 0.11 | -0.05 | 0.16 |
| P20 wrong words | 1.42 | 1.05 | 0.37 |
| P19 usual vs m7 | 1.11 | 0.64 | 0.47 |
| P19 usual vs j7 | 0.19 | 0.16 | 0.03 |

About 40% of the dubbing gap is plateau. That responds to what the video looks like overall, not only to timing [inference]. The jaw paste restores nearly all of the plateau and about 74% of the trough. G1 noted this split for P13/P16.

Also: the audio features are zero-padded at +-15 shifts (`SyncNetInstance.py:25`, `run_syncnet.py:16`), so on 3 s clips dummy comparisons enter the median [read].

## 3. Alternative explanations

| alternative | status | why |
|---|---|---|
| Static seam, colour, blur of the pastes | **Mostly ruled out as sufficient** | Same paste code gives 0.11 on own words [run] |
| Seam that only hurts when mouth and jaw disagree (open mouth, closed chin) | **Open** | Predicts the same P17/P20 pattern |
| Amount of generated pixels | **Largely ruled out for P19** | Cheek polygons add *more* area than the jaw polygon (about 39.8k vs 32.5k source pixels, real landmarks) and recover 21% [run]. Location differs, so not a perfect control |
| Chin texture (j7 pastes smooth skin, detail 0.27 vs 0.99) | **Open, partly argued against** | P17 has the same texture difference and almost no gap. j7 still changes motion, texture, outline and colour-correction ring together (`tight_batch.py:91-95`) |
| Face-wide motion energy or amplitude | **Open** | No arm with the same motion and wrong timing has been scored. The plateau shift fits it |
| Face crop or tracking differences | **Open** | S3FD re-detects each clip; box is max(h,w), median over 13 frames (`run_pipeline.py:129-146`). A lower chin can change crop scale and centre. Crops were deleted (`score_sync.py`), so unchecked |
| Audio or muxing differences between pastes | **Ruled out** | One ffmpeg command for all arms (`tight_batch.py:129`); audio lag 0 ms on the P17 usual-paste clips [run] |
| Source jaw *motion* to old words | **Not the whole story** | P16 frozen still 0.78 (input frame was also frozen) |
| Generator differs between matched and mismatched | **Real, does not break paired gaps** | The input frame is also the reference. The usual paste itself loses 0.64 [0.39, 0.88] from P17 to P20 on identical audio [run]; tight loses 1.95 |

## 4. Is SyncNet gameable by loudness-driven jaw motion?

**Unknown; plausible.** SyncNet sees a colour crop of the whole face and neck in 5-frame samples against audio features that include energy (G1). A jaw opening with the loudness envelope is an obvious cue [inference]. G1 also cites generators scoring above real video. No result of ours tests it yet.

## 5. P21 and P22: fix before reading them

P22 (`27-p22-jaw-warp-controls.md`, arms x7 time-reversed and e7 loudness) was committed during this review. It is the right idea. Do not change its rules after the fact; add arms. Weak points:

1. **The warp lags.** `tight_batch.py:59` is a causal 0.5/0.5 recursive filter: 1 frame delay for slow motion; at a 4 Hz syllable rate about half a frame and roughly 60% amplitude [inference from the formula]. Dubbing already sits at +1 frame. A P21 failure would not reject the idea. (H1 also flags this.) It also lags w7, x7 and e7.
2. **Time reversal is not wrong timing in the middle** (`:135`). Frame i gets frame 74-i; about 7 of 75 frames are within 6 frames of their true time. A circular shift by half the clip avoids this.
3. **e7 amplitude is not matched to w7** (`:77-80`). Its range is the 10th-95th percentile of source jaw positions. A low e7 score could just mean a smaller movement.
4. One window, 24 sentences. No crop, mouth-hidden, wrong-audio or j7 timing control.
5. P21 rule (c), chin detail >= 0.75, is near-automatic: the warp uses real pixels, and the fixed detail box sees shifted content.

## 6. Minimum extra controls (proposed; write down before running)

One UNet pass per sentence, same mouths in all arms. At least **32 sentences x 4 source windows** (8 per window, or fully crossed); bootstrap over sentences and windows.

New arms:

- **w0**: warp with centred [0.25, 0.5, 0.25] smoothing (primary).
- **s7**: w0 with the generated jaw track circularly shifted by 37 frames.
- **wM**: constant clip-mean displacement (shape, no motion).
- **eM**: loudness-driven, with vertical displacement mean and SD matched to w0 per clip.
- **jS**: j7 with the jaw-polygon pixels taken from frame i+37; mouth patch unchanged. Separates jaw *timing* from jaw *texture and area*.

Scoring variants (CPU, small SyncNet wrapper): **fixed crop box** shared by all arms; **mouth greyed** (same box all arms); **wrong audio**.

Pass rules. D = C(usual) - C(m7); gain(a) = C(a) - C(m7). Read only if D >= 0.6. Each verdict needs the same sign on LSE-D, and trough and plateau are always shown.

| rule | pass condition | if not |
|---|---|---|
| Timing | C(w0) - C(s7) >= 0.4 D, lower bound > 0 | if gain(s7) >= 0.5 gain(w0): any jaw motion games it; no sync claim from warps |
| Motion vs shape | C(w0) - C(wM) >= 0.4 D, lower bound > 0 | recovery is static chin shape |
| Loudness | gain(eM) <= 0.3 gain(w0): not gameable here | >= 0.8 gain(w0): gameable; drop "needs the generator" |
| j7 source | C(j7) - C(jS) >= 0.6 gain(j7): timing | jS keeps >= 0.6 of gain(j7): texture or area |
| Crop | D moves < 0.2 and j7 recovery moves < 0.15 with a fixed box | tracking is part of the result |
| Mouth hidden | usual-m7 gap >= 0.3 D, and w0 recovers >= half of it | jaw evidence is not what is being read |
| Floor | right minus wrong audio >= 1.0 in every arm on >= 90% of clips | scores too weak to compare |
| Replication | j7 recovery >= 0.6 in at least 3 of 4 windows | 83% was window-specific |

In between = inconclusive. These thresholds are my judgment. After any pass, the owner's blind eye decides (rule 13).

## 7. Safe wording

> "On one presenter and 3-second clips, a mouth-only paste scored 1.1-1.4 lower on SyncNet confidence than MuseTalk's lower-face paste when the new words did not match the footage, and about 0.1 lower when they did. In one window (24 sentences), also pasting the generated jaw and chin region recovered about 83% of the gap; cheek regions recovered about 21%. This points to the jaw and chin region. It does not yet show that jaw *motion*, rather than its texture or how SyncNet reads the face, is the cause, and no viewer has judged it."

Avoid: "because the jaw does not move", "83% of the sync" without "SyncNet, one window", and calling P19 a replication. Report row E1 (`RESEARCH_REPORT.md:131`) should add "one window" to the 83% and mark it weak (rule 3).

## 8. Priority

1. When P21/P22 finish: report trough and plateau, offsets, and applied displacement SD per arm; treat a P21 failure as confounded by lag.
2. Re-score existing P19 clips with a fixed crop box, mouth greyed and wrong audio (no GPU). Cheapest way to kill or support the claim.
3. Run jS. It is the one direct test of "motion" for the 83% number.
4. Run w0, s7, wM, eM over 4 windows and 32+ sentences.
5. Blind eye test: does the owner even see the dubbing gap (m7 vs j7 vs usual)? If not, the mechanism matters little for the product.
6. Then a second face with a different jaw. Commit the `src_*` generation command.
