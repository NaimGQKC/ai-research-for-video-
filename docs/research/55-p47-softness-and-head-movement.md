# P47. Does the made mouth get softer when the head moves? (diagnostic, 2026-12-25, 01:55)

**Why.** The owner saw "diffusion with movement" on pair 6 (presenter_1, both versions).
**How.** `harness/eval/p47_motion.py`, the 28 P41 `shift` clips: head speed per frame, detail of the lower face in the made and the real picture, slowest third against fastest third of the frames. Exploration: no pass rule was written, clips known.

| mean of 28 clips | slow third | fast third |
|---|---|---|
| made detail / real detail | 0.68 | 0.67 |
| real detail, fast / slow | | 0.96 |
| made detail, fast / slow | | 0.94 |

- **On average hardly.** Relative to the footage the made mouth is soft all the time, about two thirds of real detail, moving or not. Rank link of speed with detail: made -0.24, real -0.14.
- **presenter_1 is the softest of all 28** (0.53 slow, 0.49 fast) and has the fastest moments (25 px per frame); its real footage also blurs when moving (0.83). So the owner picked out the worst clip of the set.
- Limit: this measures the amount of detail, not detail that swims or a mouth that sits wrongly on a moving head; both could also look like "diffusion with movement". 3 s clips, 6 people.
- Next idea: find out why presenter_1 is so soft (face size in the crop, blur in the example frame, angle) before trying a fix.

## Why is presenter_1 the softest? (02:10, `harness/eval/p47_why.py`; stopped at a time limit after 26 of 28 clips)
Its example frames are blurry: 0.78 of the average detail of its own footage, the lowest of the 26 (next: omar_2 0.84; most are 1.0 to 1.15). The `far` rule picks wide-open mouths and never looks at sharpness. One clip fitting an idea is not proof: omar_2 also has blurry examples and a normal result (0.66), and raphael_1 and _2 are soft (0.55 to 0.58) with sharp examples. Test: doc 56.
