# P48. Example frames that are open and sharp

Written 2026-12-25, 02:15, before any clip.

**Idea.** The model copies the look of its example frame. `far` picks the widest-open 20 % at least 15 frames away and ignores blur. `sharp`: widest-open 40 %, of those the sharper half, nearest in time (`harness/product/seam/p48_cfg.py`). Picking good reference frames is a known idea; no claim of newness.

**Practice, 4 known clips, 20 passes, only `ref_map` changes, same seed:**
| clip | example detail old -> new (footage) | example opening old -> new | expected |
|---|---|---|---|
| presenter_1 | 1.82 -> 2.46 (2.26) | 0.203 -> 0.187 | clearly sharper |
| en_omar_2 | 4.70 -> 5.36 (5.45) | 0.230 -> 0.213 | a little sharper |
| presenter_3 | 1.55 -> 1.84 (1.64) | 0.202 -> 0.186 | a little sharper |
| en_william_3 | 1.79 -> 1.74 (1.56) | 0.265 -> 0.253 | control: no change |

**Go on** if presenter_1's finest detail (`p44_detail.py`) rises by at least 0.05, no clip loses more than 0.03, mean opening falls by at most 0.01, mean LSE-C by at most 0.3, stuck rises by at most 0.03, and stills show no new fault. If presenter_1 does not rise, the idea is dropped: blurry examples are then not the cause.
**Then** a design audit and held-out clips with blind pairs. These 4 clips showed the problem or were picked by me, so they can support no claim.
