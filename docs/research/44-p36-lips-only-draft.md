# 44 - P36: draft only around the lips (exploration, 2026-12-23)
Question: can LatentSync paint skin and beard from scratch while our draft still decides how far the mouth opens?
Method: LatentSync runs all 20 passes from noise. Before the last 7, the picture around the lips (hull of drawn and real lips, grown by 12 px of 512, soft edge) is swapped for our draft at the same noise level. Known trick: region-wise start strength (blended / differential diffusion). Same seed and settings as doc 43. Cost: as slow as LatentSync alone; quality comes first.
Practice clips: en_william_3, en_omar_2 (clear failures of `mix`), en_william_1, en_kendra_1. All four are now tuning clips.
Aims, written before the run: detail above the lips at least 90 % of `ls`; mouth opening at least 80 % of the way from `ls` to `mix`; no visible edge in stills.
If it works: held-out test on NEW footage windows (the originals are 3 to 4 minutes long; only 15 s of each was used), rules first.

## First two clips (the two clear failures of `mix`)
Detail share of real, above / below the lips: en_omar_2 `mix` 0.76 / 0.52, `ls` 0.90 / 0.75, lips-only 0.91 / 0.71. en_william_3 `mix` 0.47 / 0.53, `ls` 0.78 / 0.68, lips-only 0.62 / 0.69.
Stills: beard and moustache of en_omar are clean again, no stretched hairs. en_william keeps a soft step above the upper lip (80 % of `ls`, below the 90 % aim).
Added variant: draft enters earlier (last 0.55 of the passes), so more passes are left to blend the lip edge. Same two clips.
