# P72: keep what never changes about a person (idea 4 of doc 75)

Written on 28 December 2026 before any clip was made. Code: `harness/product/person_store.py`, job keys `store`, `store_at`, `store_key` in `harness/eval/profile_latentsync.py`.

**Stored per person, from their one clip:** the face points of every frame, the two encoded pictures of every frame, and the lip network's first answer without sound. None of these depends on the words, because every video starts from the same noise. Nothing extra to film; the first video fills the store.

## Step 1: is it the same picture?
Two people, 3 s each, 4 passes, free face finder. Per person three runs on the same footage: `norm` new words without a store, `fill` old words filling the store, `from` new words out of the store.
**Pass:** `from` against `norm`: mean difference in the mouth area under 1 of 255, and no frame above 2.
**Control that the measure can see something:** `fill` against `norm` (other words) must differ clearly more.
The encoder adds a tiny random part, which the store freezes, so the difference will not be exactly 0.
**Time:** seconds for faces, encoding and network, `from` against `norm`.

## Step 2, only if step 1 passes: does it help between real videos?
A stored answer is only found again if the next video uses the same 16 frames with the same example frames. So the piece of footage must start on a multiple of 16 and each frame's example frame must be fixed per person. Both are changes to the picture choice, and need their own test on the practice clips against the P54 limits.

# Result of step 1 (28 December): passes
| | from the store against normal | other words against normal |
|---|---|---|
| en_kendra_1 | 0.01 of 255 (worst frame 0.02) | 6.48 |
| en_omar_1 | 0.01 (worst 0.04) | 8.52 |

Encoding 6.3 s to 0, network 90 s to 79 s for the second person. (For the first person the times are not comparable: the laptop was cool in the first run.) File: 6 MB for 3 s of footage. `results/p72_store.txt`.

# Step 2, written before the clips: two real videos of the owner
**Changes in `lips.py` (only with `LS_STORE=1`):** the piece of footage starts on a multiple of 16; each frame's example frame is chosen by the same rule as before (nearest open mouth at least 15 frames away) but from the whole footage, so it is the same in every video. Near the ends, where that example lies outside the piece (0 to 11 % of frames), the piece's own choice stays and is calculated normally. Measured on six pieces: 63 to 88 % of the examples stay the same, and distance (20 frames) and opening (0.28) are equal on average. The smoothed cut of each frame is stored too, because it depends on where a video starts.

**Runs, 4 passes:** `v12s1` the English house video, fills the store. `v13s1` the Spanish one, out of the store. `v13n1` the Spanish one again with the same examples and no store.
**Pass:**
1. `v13s1` against `v13n1`: mean difference in the mouth under 1 of 255, no frame above 2.
2. `v12s1` against `v12f4` (same words, footage and passes, 28 % other examples): LSE-C at most 0.3 lower, offset the same, no new fault in the stills of the 8 most different frames.
3. At least 10 % less time for faces, encoding and network together.
**Weak:** one person, two videos; point 2 is one pair. If all pass, the store becomes the default for a person's second video, and the owner's next finished video uses it.
