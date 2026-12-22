# 35 - Fault finder (design) and P27, the mouth-corner fix

Date: 2026-12-22. The owner approved the design in chat. P27's rules below were written before any fix was run.

## Fault finder: what it is
An automatic check that looks at a finished clip next to the ORIGINAL footage and names visible faults. It does not judge taste.
It only works where we have the original footage, so it is not a general deepfake or video-quality judge.

| Check | Fault it looks for | Status |
|---|---|---|
| 1 corner leftover | dark dot beside a mouth corner ("hole") | built: `harness/eval/faults/orphan.py` |
| 2 seam | colour or edge step where the pasted area ends | planned |
| 3 covered or wiped object | microphone or other thing over the mouth is damaged | planned (`occluder_mask.py` exists) |
| 4 soft mouth, flicker | blurry teeth, flicker over time | planned |
| 5 lips do not follow | SyncNet score (biased towards SyncNet-trained models) | exists |
| 6 footage intake | face too small or soft, turned away, object over the mouth | planned |

Trust rule for each check: (a) catches faults planted on real footage (held-out faces, at least 30 planted and 30 clean clips:
area under the ROC curve >= 0.90, false alarms on clean <= 10 %), then (b) agrees with people on clips it has never seen
(they note the fault and roughly when). Until (b), it only flags. The owner's eye decides.

Known weak spots: planted faults are not the same as real ones; a check written for a fault can reward a fix that only
hides it from the check; the inside of the mouth is SUPPOSED to differ from the original, so full comparison only works
outside the lips; beards and dimples can look like leftovers.

## Root cause of the "hole" (seen before the rules were written)
The model draws the mouth narrower than the real one (width 0.78-0.96 of real on the 10 morning clips). The tight paste ends
about 5 px (at 256-px face scale 3.5) beyond the real corner point. The outer tip of the old corner line or dimple stays,
separated from the new mouth by clean skin: a dark dot. Seen in zoomed frames of `enph05hb` (frames 17-35).
Check 1 flags the same frames. The warp does not change this (same paste).

## P27: does a wider paste at the corners remove the leftover?
**One change:** add to the paste mask a small area reaching K px (256-px face scale) outward from each real mouth corner.
Arms: `s7` (current), `k6`, `k10` = s7 plus the corner area with K = 6 or 10. Same generated mouths for all arms.

**Tuning set (already seen):** the 10 morning clips. K is chosen there (the smaller K if both pass there).

**Held-out set (32 clips, 5 faces):** the 17 unused sentences of the four faces without a headset microphone
(en_kendra, en_sudha, en_william, en_omar; mismatched words, windows from P23) plus 15 presenter sentences not in the
morning set (first 15 of `p14_items.tsv` other than enph05hb and esre03hb). Headset-microphone faces (16 more clips) are
reported separately: check 1 also fires on a damaged microphone, which this fix does not address.

**Measures, per clip:** (1) share of frames with corner leftover (check 1, excess > 10); (2) LSE-C.
**Pass (all needed):**
1. Held-out mean share of flagged frames falls by at least half, and the 95 % bootstrap range (over clips) of the drop is above 0.
2. LSE-C(K) - LSE-C(s7): lower 95 % bound above -0.10.
3. By eye (blind, owner or outside reviewer, pairs s7 vs K): the hole is named less often and no new fault appears.
If 1 passes and 3 fails, the fix fails. Check 1 measures the very thing the fix removes, so rule 1 alone proves little.
**Fails or unclear:** report as such. Next idea then: move the real corner inward (warp) instead of widening the paste.

**Check 1 validation (rule (a) above), same held-out faces:** planted = a dark dot with a light gap beside a corner on an
original frame, three strengths; clean = the real mouth crop pasted back through the same resize and paste code.

## Steps
1. Save generated mouths for the held-out clips (GPU). 2. Validate check 1 on planted faults. 3. Tune K on the morning clips.
4. Run all arms on held-out clips, score check 1 and SyncNet. 5. Audit, blind video, eye test.

## Amendment 1 (2026-12-22, after the design audit, before any fix arm was run)
The audit (independent agent) found the first design unfit. These rules REPLACE the P27 rules above.

**Corrections to the root cause.** With the same detector on the real crop, the model's mouth is 0.87-1.02 of the real width
(not 0.78-0.96 on all 10 clips). The pull-in is clear on the presenter (0.92), mostly at the left corner, and absent on en_kendra
(1.02) and en_sudha (0.99). Some of it may be the different words, not the model. "The warp does not change this" is withdrawn.

**Check 1 is UNVALIDATED.** It misses many planted dots at threshold 10 (audit: 3 %, 35 %, 64 % caught at darkness 20, 35, 50),
original footage often scores above 10, and blurring the picture lowers it. So it only screens; it cannot decide P27.
Planted faults plus a clean paste-back cannot validate it either (circular). It needs people's labels on zoomed crops.

**Arms:** `s7`, `k6`, `k10`, and `blur` (s7 with the corner area blurred: shows how much blur alone lowers check 1).
The colour correction of the paste is computed without the corner area, so only the corners change.

**Tuning:** only the 5 morning clips without a headset mic (enph05hb, esre03hb, en_omar_3, en_kendra_1, en_sudha_2).
If neither K halves the flagged share there and looks right on zoomed frames, stop: no held-out run.

**Held-out (32):** presenter clips now use footage windows the tuning clips never used (frames 75-375); the four English faces
use unused sentences and their own windows. Only en_william is a wholly unseen face, and no Spanish face is in the set
(Spanish is only dubbed onto the presenter). So the result can speak to these five faces, not to new people in general.

**Decision (all needed for PASS):**
1. Blind eye test, 30 pairs drawn at random from the held-out set (seed fixed), sides randomised, s7 against the chosen K,
   zoomed on the face. Per pair: which has less of a hole or dot beside the mouth (left / right / same), and any new fault.
   PASS needs at least 10 decided pairs, K winning them at p < 0.05 (two-sided sign test), and a new fault named for K in
   at most 3 of 30.
2. LSE-C(K) - LSE-C(s7): lower 95 % bound above -0.10, bootstrap over faces and then clips.
**NO EFFECT:** fewer than 10 decided pairs. **WORSE:** s7 wins at p < 0.05, or new faults in more than 3 pairs.
Check 1 and corner sharpness are reported per face, as information only.

**Rule breach to record:** the held-out mouth pictures were generated before the audit (generation only, no arm run). The 15
presenter ones are being redone with the new windows. Headset-mic clips: 15, not 16.

## P27 held-out numbers (2026-12-22; the decision, the blind eye test, is still open)
32 clips, 5 faces, K=10 against s7. `results/round3/p27_summary.json`, `p27_sync_held.csv`.
- LSE-C 4.30 (s7) against 4.32 (k10): difference +0.02 (-0.03..0.07), bootstrap over faces then clips. Sync rule met.
- Check 1 (unvalidated, information only): flagged frames 17.1 % to 8.3 %. Per face: presenter 23 to 9 %, en_omar 32 to 14 %,
  en_sudha 16 to 16 %, en_william 2 to 2 %, en_kendra 0 to 0 %.
- Cost: the corners are smoother (sharpness against original: presenter 0.28 to 0.18, en_omar 0.51 to 0.26). Possible new fault.
- Script mistakes made and fixed during the run: the tuning script ran on import (crash before any result), and the first
  scoring pass had no ffmpeg on the path (all scores empty, rerun).
- Blind video: `ai-video-work/review/p27_corner/p27_blind.mp4`, 30 pairs; key private.

