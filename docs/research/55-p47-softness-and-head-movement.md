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
