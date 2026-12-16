# 06 - Experiment plan: small-scale screening, then go deep where there is signal

Goal (user, 2026-12-16): talking-head video that runs on a phone, or at least a weak corporate laptop (no big GPU), with lips that look right. Cloud allowed only for rare, one-time or flagged work. Slow is acceptable; quality and low cost are not negotiable.

## Cost tiers to report against (our GPU is NOT the target)
| tier | what | what we measure here |
|---|---|---|
| A | phone | proxy: peak memory (target well under 4 GB), compute per second of video |
| B | weak corporate laptop (no discrete GPU, 8-16 GB RAM) | proxy: CPU-only time per second of video, peak RAM |
| C | our laptop (2080 Super, 8 GB VRAM) | seconds, peak VRAM (logged by run_*.ps1) |

## Method (so results can be trusted)
- Every run is scored by `harness/eval/score_runs.py` into `results/ledger.csv`: seconds, peak VRAM, SyncNet LSE-D/C, closure_depth, art_p90, sharpness of mouth/chin/eyes vs real source.
- Same source clip and same 10 sentences; change ONE thing per experiment; keep the baseline rows (MuseTalk 1.5, LatentSync 1.5 at 20 steps).
- Screening rule: a change "has promise" if it cuts cost >= 2x with quality inside the noise band (LSE-C within 0.5, closure_depth within 0.1, chin_vs_eyes not worse), OR improves quality at the same cost. The noise band comes from the spread across the 10 baseline sentences; single-clip differences smaller than that are not claimed.
- SyncNet is biased toward LatentSync (trained on it): never use LSE alone to rank LatentSync vs others. Human blind ratings remain the final judge (sheet ready, 5 volunteers needed).
- Report honestly: failures, inconclusive results, and what was not measured.

## Queue (cheap first; each gets a section in the log with data)
| id | idea (from the six) | test | status |
|---|---|---|---|
| E1 | fewer steps | LatentSync 20/10/5/2 steps on s02_en, s06_es | running. First data: time 126 s (20) -> 104 s (5): steps are NOT the main cost |
| E2 | find where time goes | time split per stage (face detect, audio features, VAE, UNet, paste-back) | next |
| E3 | less memory by going slower | CPU offload, VAE tiling/slicing, smaller batch; peak VRAM | queued |
| E4 | reuse work between frames | generate at half frame rate + interpolate; reuse static background/crop; skip silent frames | queued |
| E5 | quantization | 8-bit weights for the UNet (if tooling works on Windows); check teeth/patch sharpness | queued |
| E6 | draft and verify | per-chunk metrics flag bad chunks of the cheap model; estimate cost if only flagged chunks go to the stronger model | queued |
| E7 | audio -> mouth shape first | feasibility: can audio features alone predict mouth opening (leave-one-out on the 6 real clips)? | queued |
| E8 | weak laptop | CPU-only run of each model: seconds per second of video | queued |
| E9 | the soft patch | cheap post-fix on the lower face (sharpen / restoration); chin_vs_eyes before/after (needs human check) | queued |
| E10 | one-time personalisation | feasibility of adapter fine-tune on 8 GB using the real clips | later night |
Further ideas get appended here when evidence suggests them.
