# 37 - P29: the lips come out too dark (2026-12-22)

**Finding.** On 19 saved clips (7 faces) the drawn lips are darker than the person's own lips on almost every clip: about 5-9 lightness points on the
presenter, 16-19 on the bearded man (en_omar), 14 on es_jordi, 7-8 on es_marta, 1-9 on en_william, about 0 on en_kendra (`results/round3/lip_colour_s7.csv`; scale 0-100).
Lip sharpness (Laplacian variance on lip skin) is 0.04-0.30 of the original, so the lips are also much smoother than real ones. P29 does not touch that.

**Two causes.** (1) The model itself draws lips darker (raw output 2-12 points too dark on 9 clips).
(2) Our own colour match adds to it on bearded faces: it compares the average colour of a ring around the mouth, and in that ring the real beard is darker than
the drawn one, so the whole mouth is pushed darker (-6 to -7 on en_omar, -8 on es_jordi). This is a fault of our paste, not of MuseTalk.

**Fix, tuned on** en_omar_3, en_omar_0, en_william_1, es_marta_0, enph05hb, enre02hb, en_kendra_1, es_jordi_1, en_sudha_2:
`sk` = colour match from the bright (skin) part of the ring only, medians, shift smoothed over time (sigma 3 frames);
`sk5` = sk + the drawn lip skin moved half way to the person's own median lip colour (one constant per clip; lightness factor capped at 1.7 before halving).
Full strength was tried and rejected by my eye: shiny, over-bright lower lip.

## Rules (written before the held-out run; settings frozen)
Clips: the P27 held-out list minus the three used above (en_omar_0, en_william_1, enre02hb) = 29 clips, 5 faces. One short of our 30-clip rule; faces are not new, only the clips.
1. Sync: LSE-C of sk5 minus s7, lower 95 % bound (bootstrap over faces, then clips) above -0.10.
2. Flicker: frame-to-frame change of lip lightness for sk5 at most 1.2 x s7 (median over clips), and no clip above 1.5 x.
3. Colour: reported, but it is NOT evidence of better quality, because the fix aims at that very number.
4. Decision: blind eye test, s7 against sk5, 20 pairs. Better = sign test p < 0.05 with at least 10 decided pairs, and new faults reported on at most 2 of 20.
CPU-only change on saved outputs; no separate design audit was done.

## Held-out results, 29 clips (`results/round3/p29_colour.csv`)
Flicker rule met: frame-to-frame lip lightness change sk5 / s7 = 1.01 (median), 1.17 at most.
Lip lightness error against the person's own lips (s7, sk, sk5): en_omar -17.9, -13.7, -6.9; presenter -7.6, -6.5, -3.6; en_william -4.2, -3.8, -2.0;
en_sudha -2.1, -2.0, -1.2; en_kendra 0.7, 0.1, 0.1. (Aimed at by design, so not proof of quality.)
Sync: LSE-C 4.29 to 4.35, difference +0.06 (-0.02..0.13), 29 clips, sync rule met.
Eye test: `ai-video-work/review/p29_lipcolour/p29_blind.mp4` (20 pairs, 60 s), open. No quality claim until it is answered.
