# 42 - P34: our model draws the movement, LatentSync repaints the look (2026-12-23)

Why: the owner prefers our mouth movement and LatentSync's picture (doc 40). LatentSync opens the mouth less (0.16 against 0.21 of mouth width) and leans on the old mouth more.
Idea (SDEdit, a known method; using it across two lip-sync models is what we try): put noise on our finished draft (doc 41 `auto`) and let LatentSync do only the last share of its 20 passes.
Exploration on 3 tuning clips (en_william_1, en_kendra_1, enph05hb), share 0.35 / 0.55 / 0.75, against LatentSync alone (same settings, last-chunk fault fixed). Guidance 1.5, closed-mouth reference, seed 1247.
Looking for (written before the run): mouth opening close to the draft's, picture close to LatentSync's by eye, LSE-C not below the draft's. If a share does all three, it goes to a held-out test with its own rules.
If no share does, the idea is dropped.
