# Compute plan for the real target: short clips of 5 to 8 s, quality version, weaker graphics cards

Written 2026-12-25, 02:20. The owner set the target today: quality is good enough, cut compute without losing it, then the voice, then the social media format. The quick version (MuseTalk) is not wanted.

**Start point (RTX 2080 Super, 3 s clip, person prepared):** 20 passes 387 s, 10 passes 236 s (mean of 4). Three variations made one by one: about 19 and 12 minutes. Needs about 4 GB on the card (4.6 GB reserved), so 6 GB cards should fit and 4 GB cards not; untested.

**Variations.** A new random start gives the same mouth movements (P43, doc 51), so three seeds are close to three copies. Real variation needs another voice take, another stretch of footage, or another script line. Preparation of the person is then shared.

**Order of tests** (each one change, on top of what passed before)
1. P46: 10 passes instead of 20. Running.
2. **P49: guidance only where needed.** Each pass runs the network twice, with and without the sound, and pushes the result towards the sound. Leaving out the run without sound halves a pass. Known trick (guidance in part of the passes).
3. P50: reuse of inner results between neighbouring passes (DeepCache, known; the official code has it at interval 3; warned to change lip detail).
4. The fixed part: about 60 s of the 236 s are not the main network (picture coding, pasting, files). Paste and coding could run while the network works; shared between variations.
5. Compiling the network (open request in the official code, claims about 2 times). Needs research on Windows first.

## P49, rules before any clip
Base: the four P46 practice clips with 10 passes. Arms, same seed: `g1` no guidance at all (half of the network runs), `early` guidance only in the first 5 of 10 passes (three quarters). Config key `cfg_win`, list `p31/p49.json`.
An arm goes on if, against 10 passes with full guidance: opening at most 0.01 lower, LSE-C at most 0.3 lower, fine and medium detail at most 0.03 lower, boil within 0.10, stuck at most 0.03 higher, border jump (offsets 0, 4, 8, 12) at most 0.10 higher, stills without a new fault. If both pass, `g1` is taken. Losses add up: against 20 passes the total may not exceed the same limits. Then a design audit and a held-out test with blind pairs.

## Target corrected by the owner (02:12)
Hooks of **5 to 8 seconds**, and **one run may be enough** if quality is high. Memory must stay **under 6 GB, lower is better**. Speed is now judged as one 5 s and one 8 s clip.

Memory, measured (peak used / peak held by the program): 3 s clip 3.9 / 4.3 GB; 14.5 s 4.1 / 4.6; 17 s 4.1 / 4.6 GB, so it hardly grows with length. Same with 10 passes. The makers state 18 GB for LatentSync 1.6. Our own first 45 s run reached 6.2 / 7.8 GB before the pictures were moved to normal memory. The Windows desktop needs some on top.
Logger: `gpu_track.csv` (memory, load, heat, power every 5 s). To do: an 8 s clip with the program limited to 5 GB (`LS_CAP_GB=5`), which fails if it asks for more. That shows it fits, not how fast a real 6 GB card is.
Memory does not make a laptop hot; the length of full load does. Here the card sits at 80 to 87 C and pauses to cool.

Expected on this laptop from the 14.5 s run (4.4 s per frame) and 39 % less for 10 passes: 5 s clip about 9 min, then 5.6; 8 s clip about 15 min, then 9. To be measured.

**iPhone, worked out, not tested.** Apple's own table (github.com/apple/ml-stable-diffusion, iOS 17, 2023): iPhone 14 Pro Max 7.9 s for one 512x512 picture with 20 steps, 2.69 steps per second. One video frame costs about one such picture, without the motion layers. So at best: 5 s clip 16 min with 20 passes, 9 with 10; 8 s clip 26 and 14 min. Heat, motion layers and picture coding make it longer. It would also need converting the model for Apple's chip and less memory than today. This replaces the 12 to 15 s per picture for phones in doc 49 as far as iPhones are concerned.

# After the two research reports (02:30): new order and rules

Reports: `lit/K1_less_work_per_clip_2026-12.md`, `lit/K2_run_it_faster_2026-12.md`. All their savings are arithmetic, not measurements.

**Correction:** 236 s for 10 passes was the mean of 4 practice clips. The first 18 held-out runs average 263 s (204 to 323). Heat pauses make single timings unreliable: count network runs, and time in A-B-B-A order.

**Own guard was wasteful:** it looked at the temperature every 10 s, so each pause lasted about 10 s even when the card had cooled in 5. Now every 2 s, same limits (pause at 87, go on at 78 C). It changes from the P46 timing list on, for both arms alike; older wall times are not comparable with new ones.

New numbering: P50 pass plans, P51 crop, DeepCache moves to P52.
All three use the four P46 practice clips, same seed, base = today's 10 passes, and **the limits written for P49 above**. One change per test. Practice only: no claim, then a design audit and a held-out test of the combination.

- **P49** gets a third arm, `mid`: guidance in steps 301 to 701 only (5 of 10 passes). Reason: the guidance-interval paper found guidance harmful at high noise and useful in the middle, and `early` keeps exactly the noisy passes. If `g1` passes it is taken; otherwise the arm of `early` and `mid` that passes, and if both do, the one with the larger opening.
- **P50 pass plans** (`harness/eval/pass_plan.py`, equal to the diffusers library within 0.000001 on a test function). Today's plan runs at 901, 801 ... 101, 1: the last pass changes about 1 % and the first is told 901 while it gets pure noise. Arms: `drop` = today without the last pass (9); `tr8` = 8 passes from 999, same solver; `dpm8` = same with DPM-Solver++ (2M); `ays7` = 7 passes on NVIDIA's list with DPM-Solver++. The cheapest arm that passes is taken.
- **P51 crop:** only latent rows 16 to 63 of 64 are computed; the repainted area is rows 24 to 60. Arms: `all` = in every pass, `from3` = from the third pass on. Expected 73 % of the work per cropped pass. Extra limit: mean skin colour inside the repainted area within 1.0 of 255 of the base per clip and channel, and no seam at the nose in the stills. `all` is taken if it passes, otherwise `from3`.
- **Later:** decode, paste and write side by side with the network (no picture risk).
- **Needs the owner's yes:** lowering the graphics clock (administrator window, undone with one command); Triton, 32 MB, for torch.compile, in a copy of the environment.

# Priority changed by the owner (02:36): size first, time second

"I mainly care about reducing the gigabytes ... so that a phone or a weak laptop can run it." Time may be long (up to 30 minutes for the video on a phone), 15 minutes for everything is the dream. A slight loss of quality is fine **outside the parts that matter, above all the lip sync**, if the gain is significant. English only for now; French is dropped.

**Size today**

| Part | On disk now | Needed |
|---|---|---|
| main network | 5.07 GB (32-bit) | 2.5 GB in 16-bit, which is what we already run; about 1.3 GB in 8-bit; about 0.7 GB in 4-bit |
| picture coder | 0.32 GB | 0.16 GB in 16-bit |
| sound reader (Whisper tiny) | 0.08 GB | same |
| face finder (InsightFace) | 0.60 GB, half of it a leftover zip | to be replaced anyway, licence is non-commercial |
| voice (Qwen3-TTS, already 8-bit) | 2.7 GB | runs before the video, so its memory does not add to it |

Graphics memory: 2.7 GB is weights, 1.1 GB is work space; peak 3.9 used, 4.3 held. The needed sizes are worked out from the weights, not tested.

**P53 smaller weights**, first in the queue. Four P46 practice clips, 10 passes, same seed. Arms: `q8` = 8-bit, one scale per output channel; `q4` = 4-bit, one scale per 32 weights (simulated: quality is real, the memory it would save has to be worked out). The first overnight tests found no loss with 8 bits on the older 256 px model; the 512 px model is untested.

**Limits changed before any P49 to P53 clip was made:** lips stay strict (opening at most 0.01 lower, LSE-C at most 0.3 lower, stuck at most 0.03 higher, no new fault in the stills). Fine and medium detail may now be 0.05 lower instead of 0.03, if the arm saves at least 15 % of the time or 0.5 GB of memory. The total against 20 passes may not exceed the same limits.

## Size log
- 2026-12-25, 04:52: `harness/product/shrink_unet.py` wrote the main network as 16-bit (**5.07 -> 2.54 GB**) and as 8-bit (**1.27 GB**). The 16-bit file holds exactly the numbers the program already runs with (every tensor compared), so the picture cannot change. The program does not load either file yet; the 8-bit form is being judged in P53.

## P53 result, 8-bit (2026-12-25, 05:21): passes the practice test
Same 4 clips and seed, 10 passes, only the weights rounded to 8 bits. Scores: `results/p53/q8_verdict.txt`.
| | 16-bit | 8-bit | limit |
|---|---|---|---|
| lip opening | 0.164 | 0.165 | 0.154 |
| LSE-C | 7.67 | 7.73 | 7.37 |
| finest / medium detail | 0.767 / 0.885 | 0.764 / 0.883 | 0.717 / 0.835 |
| boil, stuck, border jump | 0.686, 0.030, -0.024 | 0.685, 0.033, -0.025 | inside |
| graphics memory used at peak / held | 3.9 / 4.3 GB | **2.6 / 3.0 GB** (MiB: 2640 / 3072) | |
| file | 2.54 GB | **1.27 GB** | |

Stills: no difference I can see. Speed: 3.8 to 3.9 s per network call against 3.1 to 3.4 before, but the processor was busy with scoring at that time, so whether 8-bit is slower is open.
Practice only: 4 clips picked earlier, no claim yet. 4-bit is running.

## Results of the night, practice only (2026-12-25, 10:30)
4 clips each, same seed, against 10 passes. Verdict files: `results/p49/`, `results/p50/`, `results/p51/`, `results/p53/`.

| arm | lip opening (0.164) | LSE-C (7.67) | finest detail (0.767) | stuck (0.030) | network runs | verdict |
|---|---|---|---|---|---|---|
| P53 `q8`, 8-bit | 0.165 | 7.73 | 0.764 | 0.033 | same | **passes** |
| P53 `q4`, 4-bit | 0.170 | 7.77 | 0.818 | **0.105** | same | fails: stuck, skin 1 to 3.6 of 255 lighter and yellower |
| P51 `all`, crop always | 0.173 | 7.61 | 0.767 | **0.079** | 73 % work | fails: stuck, chin up to 13 of 255 darker, edge visible under the chin |
| P51 `from3`, crop later | 0.177 | 7.65 | 0.790 | **0.071** | about 78 % | fails: stuck, chin up to 6 of 255 darker |
| P49 `g1`, no guidance | **0.153** | **6.33** | 0.765 | 0.023 | 50 % | fails: lip sync |
| P49 `early` | **0.153** | **6.81** | 0.769 | 0.036 | 75 % | fails: lip sync |
| P49 `mid` | 0.156 | **6.93** | 0.765 | 0.039 | 75 % | fails: lip sync |
| P50 `drop`, 9 passes | 0.165 | 7.68 | 0.753 | 0.027 | 90 % | passes |
| P50 `tr8`, 8 passes | 0.169 | 7.68 | 0.760 | 0.013 | 80 % | passes |
| P50 `dpm8`, 8 passes | 0.169 | 7.66 | 0.754 | 0.008 | 80 % | passes |
| P50 `ays7`, 7 passes | 0.180 | 7.74 | 0.779 | 0.028 | 70 % | **passes, cheapest, taken** |

- **Guidance is what keeps the lips on the sound.** Every version that skipped the run without sound lost sync, in all 4 clips. Stopped.
- **The crop** changes the skin colour of the whole repainted area, most on the fair-skinned person. Probably because the network evens out its numbers over the whole picture and now sees another picture; not tested. Stopped.
- **7 passes start from pure noise (999), as they should; the 10-pass plan starts at 901.** `tr8`, `dpm8` and `ays7` share this and all open the lips more than 10 passes. On enph05hb their skin is 2 to 3 of 255 lighter than with 10 passes, which is **towards** the real footage (chin: 10 passes 9 to 13 too dark, 7 passes 4 to 8). No colour limit had been set for P50.
- 4 clips that I know well: no claim. Next: doc 59.

**Times of this night that must not be used:** the laptop went into standby at 06:38 (keep-awake had run out) and Windows let programs run only in short bursts: 9 s per network run instead of 3. Affected: P50 from its second clip on, all of P48. The pictures do not depend on speed. Usable: P49 `early`/`mid` about 195 s, `g1` 145 s, P51 `all` 193 s per clip, but P53 and P51 ran while the processor was scoring.
