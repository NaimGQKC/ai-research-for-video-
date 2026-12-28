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
