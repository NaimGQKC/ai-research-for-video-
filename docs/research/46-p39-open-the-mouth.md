# 46 - P39: make LatentSync itself open the mouth more (exploration, 2026-12-24)
Problem: on the 5 practice clips LatentSync opens to 0.134 on average (90th percentile), the real people to 0.211. The owner sees it as "lips not open", "not really talking".
- `early`: guidance (how hard it follows the sound) 3.0 in the passes above t = 501, 1.5 afterwards. Idea: early passes decide movement, late passes decide texture, and ghost lips came from high guidance (doc 39). Changing guidance over the passes is a known trick in picture models.
- `open`: the example frame shows the person's own OPEN mouth (widest 20 % of frames, nearest in time) instead of a closed one. Risk: copying that mouth.
- `both`.
Same 5 practice clips, seed and other settings as `ls`; one run each.
Aims, written before the run (means over 5 clips): opening at least +0.02 above `ls`; detail above the lips at least 95 % of `ls`; similarity to the old mouth at most +0.10; flicker at most 1.15 times `ls`; no ghost lips or new glaring fault in stills. Five clips can only pick a candidate, not prove anything.
