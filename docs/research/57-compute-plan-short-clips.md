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
