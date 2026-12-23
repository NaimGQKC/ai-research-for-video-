# 44 - P36: draft only around the lips (exploration, 2026-12-23)
Question: can LatentSync paint skin and beard from scratch while our draft still decides how far the mouth opens?
Method: LatentSync runs all 20 passes from noise. Before the last 7, the picture around the lips (hull of drawn and real lips, grown by 12 px of 512, soft edge) is swapped for our draft at the same noise level. Known trick: region-wise start strength (blended / differential diffusion). Same seed and settings as doc 43. Cost: as slow as LatentSync alone; quality comes first.
Practice clips: en_william_3, en_omar_2 (clear failures of `mix`), en_william_1, en_kendra_1. All four are now tuning clips.
Aims, written before the run: detail above the lips at least 90 % of `ls`; mouth opening at least 80 % of the way from `ls` to `mix`; no visible edge in stills.
If it works: held-out test on NEW footage windows (the originals are 3 to 4 minutes long; only 15 s of each was used), rules first.
