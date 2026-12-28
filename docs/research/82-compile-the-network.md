# 82. Compiling the lip network (P77)

**Why.** In `v15` a network call took 3.35 s on average (351.8 s for 105 calls) against 1.92 s on a cool card (doc 65): over 40 % of the lip step is waiting for the laptop to cool. Less work per call would save time twice, and on a rented card once. Compiling (torch.compile) keeps the network and its numbers and only rewrites how the card carries them out. Reported by others: about half the time on an unnamed card (doc 74). Never tried here.

**Rules, written 28 December before the first number.** One network call, 16 frames, both branches in sequence, as in `bench_unet.py`: three timed calls after one thrown away, start below 66 C, order forwards and then backwards.

| arm | what |
|---|---|
| A | as now: torch 2.4.1, 8-bit file unpacked layer by layer |
| B | newer torch, nothing else changed (control: the version alone) |
| C | newer torch, network compiled, still 8-bit |

1. **Speed:** C at least 15 % faster per call than A. The rule before was 5 %, but this one adds an install and a waiting time.
2. **Same picture:** difference C to A no larger than twice the difference B to A, or below 1 % of the output's own spread.
3. **Memory:** under 6 GB, and no more than 1 GB above A.
4. **Preparation:** the time to compile is reported. Taken for the laptop only if one video still ends sooner, or if it can be stored.

If all four hold: one full video (the `v15` words) and the sync score, limit 0.15 below A. If C fails rule 1, it is closed for the laptop and stays open for the rented card, whose compiler behaves differently.

**Result, 28 December, 05:05.** Seconds per call, two blocks of three. The arms ran old, new, compiled, not forwards and then backwards as the rule said; heat at the end of a block was 69 to 77 C and the clock 1785 to 1830 MHz, so order explains little.

| arm | s per call | memory | difference to A (output spread 1.226) |
|---|---|---|---|
| A as now, torch 2.4.1 | 1.903 / 1.930 | 2,590 MiB | |
| B torch 2.9.1 | 1.895 / 1.927 | 2,915 MiB | rms 0.0011 |
| C compiled (58 blocks) | 2.132 / 2.142 | 2,915 MiB | rms 0.0011 |

**Rule 1 missed: C is 11 % slower.** Same picture, memory fine, 145 s of preparation. Not tuned further: some blocks reached the limit for different sizes and ran uncompiled, but even the best case is far from 15 % faster. **Closed for the laptop, still open for a rented card.** The newer torch alone gives nothing either. The install (4.1 GB, `ai-video-work/compile/env`) is not used by the app.

**What this leaves on the laptop:** the card is busy with arithmetic, not with overhead. Fewer or smaller calculations help (3 passes, fewer drawn mouths), and so does less heat: about 43 % of the lip step in `v15` was waiting to cool. The lower clock needs the owner's click.
