# Research map (2026-12-21): what each result opened, and what would close it

Plain words. "Score" = SyncNet confidence (automatic lip-sync scorer; higher is better). Everything so far is ONE presenter.

## The chain so far
| Step | Question | Answer | Route it opened |
|---|---|---|---|
| P8 (eye) | Paste only the mouth on the real frame? | Looks better (one rater, few pairs, original speech) | Tight paste as the recipe |
| P10/P13 | Does it keep sync? | No: -1.3 score in dubbing; no mask width fixes it | Why? |
| P16 | Is the old jaw motion fighting the new audio? | Not mainly: -0.78 even with a still source | Seam/blur, or a missing jaw? |
| P17 | Same test with his own matching words | Loss almost gone (0.11) | So not seam/blur |
| P20 | Own voice, wrong words | Loss back (1.42) | Words vs footage, not the voice |
| P19 | Which area matters? | Jaw/chin (83%), cheeks little (21%) | Give the jaw back without losing real skin |
| P21 (running) | Warp the real jaw to follow the drawn one | - | Product recipe, if it also passes the eye test |
| P22 (queued) | Is the scorer fooled by any jaw motion? | - | Decides whether P21's score means anything |

## Open routes, with a kill rule for each
1. **Jaw warp** (P21). Kill if it wins back < half the gap, loses chin texture, or visibly bends the collar/background.
2. **Metric honesty** (P22, H2). If time-reversed jaw motion also raises the score, stop using SyncNet to judge anything that moves the jaw.
3. **Human judgment** (`review/dubbing_v2`, then a warp pair). If viewers see no difference between tight and usual paste in dubbing, the 1.3-point gap does not matter for the product.
4. **More faces** (H3 is finding openly licensed clips; downloads need the owner's OK). If the jaw result does not repeat on 3 of 4 new faces, it is a one-face effect.
5. **Voice** (F2). Likely the biggest "fake" tell; needs model downloads and the owner's OK.
6. **Offset** (P14). The +1 frame lag shows mainly with the computer voice; if 40-80 ms audio advance does not move the offset to 0 on most clips, drop it.
7. **Exaggeration trick** (P18). Kill if sync does not rise by 0.3 or if mouths look strange.
8. **Latent noise** (P15). Kill if flicker does not drop by 5%.

## What would make this publishable
A repeatable statement: "Mouth-only compositing in dubbing loses sync because the jaw keeps the old speech; an old, training-free jaw warp restores some of it", shown on several faces, with human ratings and controls. Today: one face, scores only, and the warp is untested. KeySync (arXiv 2505.00497) already publishes the related mask-width leakage effect, so the novelty would be the jaw-specific analysis but NOT the warp: agent H1 found Video Rewrite (1997) already warps the jaw, and VDub (2015) does it in 3D. The defensible part is measurement (where the sync loss comes from, and whether an old fix helps modern mouth-only pasting).
