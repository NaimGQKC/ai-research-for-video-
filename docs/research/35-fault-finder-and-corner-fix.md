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
