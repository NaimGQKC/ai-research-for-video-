# 42 - P34: our model draws the movement, LatentSync repaints the look (2026-12-23)

Why: the owner prefers our mouth movement and LatentSync's picture (doc 40). LatentSync opens the mouth less (0.16 against 0.21 of mouth width) and leans on the old mouth more.
Idea (SDEdit, a known method; using it across two lip-sync models is what we try): put noise on our finished draft (doc 41 `auto`) and let LatentSync do only the last share of its 20 passes.
Exploration on 3 tuning clips (en_william_1, en_kendra_1, enph05hb), share 0.35 / 0.55 / 0.75, against LatentSync alone (same settings, last-chunk fault fixed). Guidance 1.5, closed-mouth reference, seed 1247.
Looking for (written before the run): mouth opening close to the draft's, picture close to LatentSync's by eye, LSE-C not below the draft's. If a share does all three, it goes to a held-out test with its own rules.
If no share does, the idea is dropped.

## Result (3 tuning clips, one run each)
| | mouth opening | like the draft | like the old mouth | lip flicker | LSE-C | seconds per 3 s clip |
|---|---|---|---|---|---|---|
| draft (ours, `auto`) | 0.151 | 1.00 | 0.17 | 0.65 | 6.17 | about 5 |
| share 0.35 | 0.144 | 0.81 | 0.18 | 0.89 | 8.06 | about 150 + draft |
| share 0.55 | 0.137 | 0.69 | 0.21 | 0.84 | 8.39 | about 205 + draft |
| share 0.75 | 0.108 | 0.60 | 0.24 | 0.88 | 7.89 | about 270 + draft |
| LatentSync alone | 0.104 | 0.53 | 0.30 | 0.93 | 7.55 | about 315 |

By eye (7 stills per clip): lip colour and texture look like LatentSync's from 0.35 on, no second lip edge, teeth calmer than in the draft. Flicker stays at LatentSync's level, above ours.
0.35 is taken to the held-out test (doc 43): closest to the draft's movement, least copying, fastest. 0.55 has a slightly higher sync score.
