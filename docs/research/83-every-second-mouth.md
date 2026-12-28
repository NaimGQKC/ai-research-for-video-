# 83. Draw every second mouth, rebuild the ones between (P78)

Idea 2 of doc 75: up to 37 % less lip time, 26 % with a safety share. In doc 07 half rate passed in English and failed in Spanish, on the older model and with the whole picture bent.

**Step 1, the best case (no graphics card needed).** The 28 clips of 6 people that were drawn in full with 4 passes (`p70_b4`, P73) lose every second drawn mouth. Each is rebuilt from the two drawn ones beside it: movement between them (optical flow, both directions), each neighbour moved half way, then averaged. Everything else is as before. The real thing can only be worse, because there the network would also see movements twice as fast.

**Rules, written 28 December before the first number.** The P73 limits against `p70_b4`: opening -0.01, closed share -0.03, LSE-C -0.30, fine and medium detail -0.05, boil between -0.10 and +0.10 (mean of people). All must hold.
- All hold: step 2, the network itself at half rate, against 2 full passes at the same cost.
- One fails: once more with a safety share (blocks of 16 with the fastest lips keep all frames, at most 30 % of the blocks, chosen from the sound alone). If that fails too, closed.
- English only. Spanish is a separate test in step 2, because it failed there before.

**Step 1, first try: not passed.** LSE-C -0.53 (limit -0.30; every person lower, -0.28 to -0.96), boil -0.13 (outside on the calm side, up to -0.41 for one person). Opening -0.003, closed -0.006, detail -0.007 and -0.004: all inside.

**Second try, fixed before its numbers.** A clip has about five blocks of 16 frames. The one block (20 %, the most that stays under 30 %) where the sound changes fastest is kept as drawn: mean change of the log mel spectrum from one frame of 40 ms to the next, loud frames only. Same limits, last try.

**Second try: not passed. Closed.** LSE-C -0.38 (limit -0.30), boil -0.11 on the calm side, the rest inside. In numbers of people: four of six at or inside -0.30, two clearly outside (-0.47, -0.79). This was the best case, so the network itself at half rate was not run, and no graphics-card time was spent on it.
**Limit of this test:** the sync judge was trained on real video and may punish the evenness of rebuilt mouths more than a person would; nobody has looked at these clips. Lip opening and closing hardly changed.
