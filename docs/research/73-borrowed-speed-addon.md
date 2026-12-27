# P70: can a free add-on cut the passes?  (27 December 2026, written before the run)

**Idea.** The lip network was built on Stable Diffusion 1.5. For that picture model a free add-on exists (LCM-LoRA, licence OpenRAIL++, 134 MB) that lets it work in about 4 passes. We melt it into our lip network. The sound layers are left out because their sizes do not fit. No training. Our notes called this a long shot (`lit/K1`, section 6).

**What could be won.** 4 passes instead of 7 = 8 network runs per picture block instead of 14, about 40 % less network work, on the laptop and on a server.

**Practice (4 known clips).** Same clips, seed, sound guidance 1.5, solver and 8-bit file form:
- A: 7 passes, no add-on (exists, `p54_c7q8`)
- B: 4 passes, no add-on (control: maybe 4 passes are simply enough)
- C: 4 passes with the add-on
- D: 4 passes with the add-on, no sound guidance (4 runs instead of 14), one clip only

**Goes on to 28 clips only if** C is better than B and, against A, loses at most 0.05 finest detail, 0.3 sync score and 0.01 mouth opening on the average of the 4, and the stills show no blur. If B already passes, B goes on instead. Otherwise closed, no tuning of the add-on strength beyond one second try at half strength.
