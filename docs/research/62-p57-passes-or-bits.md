# P57. Passes or bits: which one makes the owner's clip softer?

Written 2026-12-25 evening, before the clip.

**Why.** On their own clip the owner preferred 20 passes with 16-bit weights over the small version (7 passes, 8-bit) and named "a little bit too much diffusion". The small version changes two things. Only the 8 bits save gigabytes; the 7 passes only save time. The owner puts size first and time second, so if the passes are to blame, more passes with the small file keep the whole size saving.

**Run:** the owner's 14.5 s again, 8-bit file, 20 passes, everything else as before (`me_me45a_q20`).
**Read-out, one clip, no claim:** difference in the picture around the mouth between (20, 16-bit) and (20, 8-bit), against the difference between (20, 16-bit) and (7, 8-bit). If the first is under a third of the second, the passes make most of the change, and the next step is a blind choice for the owner between 7 and more passes with the small file. If not, the 8-bit file has to be looked at first.
