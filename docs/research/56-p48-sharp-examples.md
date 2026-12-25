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

## Practice result (2026-12-25, 10:45): the scores pass, the picture does not
| clip | finest detail old -> new | medium detail |
|---|---|---|
| presenter_1 (expected: clearly sharper) | 0.423 -> **0.489** | 0.581 -> 0.656 |
| en_omar_2 (a little) | 0.609 -> 0.620 | 0.831 -> 0.843 |
| presenter_3 (a little) | 0.580 -> 0.601 | 0.770 -> 0.788 |
| en_william_3 (control) | 0.894 -> 0.889 | 0.930 -> 0.927 |

Order and size as predicted. Lip opening 0.203 -> 0.206, LSE-C 6.38 -> 6.38, stuck 0.041 -> 0.007. No extra compute. By eye presenter_1 is a little crisper and still soft.

**New fault: in en_omar_2 a part of the shirt collar turns into skin**, in all three finished frames looked at (6, 10, 14). The model copies what stands next to the jaw in the example frame, and the new example has another head position. So P48 **fails its own rule** ("stills show no new fault") as it is. No score saw it: they all look at the mouth and lower face, not at what surrounds it.

**Lessons**
1. Stills of the mouth are not enough: from now on whole finished frames are looked at as well.
2. The old version also softens the collar edge. The paste that stops at the face outline (`face_only`, used on the owner's clip) should remove both; it needs no graphics card. To be tried as P48b, with the rules above plus "nothing outside the face changes".

## P48b, first look (2026-12-25, 10:40): the face-outline paste removes the collar fault
Same made pictures, pasted with `render_ls(..., face=True)` (only inside the face outline). Frames 6, 30 and 60 of en_omar_2: the collar is the real one again, in the new and in the old version. Processor only. One clip, looked at by me; the other three and the scores are still to be done. If it holds, this paste becomes the standard for every version, because the old one also softened the collar.

**Other three clips (10:55):** two whole frames each looked at by me. With the face-outline paste nothing outside the face changes that I can see. In presenter_1 the usual paste smears the shirt collar and the wall beside the jaw in the *old* version too; the face-outline paste keeps both real. No edge seen along the jaw in these frames; stills only, not yet judged in motion.
**Plan, after P54 is decided:** the 28 clips with sharper examples on top of whatever P54 leaves standing, all versions pasted this way, own rules and design check first.
