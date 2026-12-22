# 36 - P28: decode only the lower face (speed), 2026-12-22

Question: can we skip decoding the part of the picture we throw away, without a visible or measurable change?

**Finding first: the laptop was slow this morning, not the code.** Same `dub_fast.py`, processor back at full speed (149 % of base clock against
35 % in doc 34): 3 s clip 5.0-5.2 s (was 8-10), 10 s clip 15.8-16.0 s, 21.4 s with one heat pause at 87 C (was 23-83), model loading 30 s (was 154).
Time per frame is now: pixel decoder 37 ms, generator 10, face points 10, warp + paste + encode 5.

**Method.** The SD VAE decoder's low-resolution part runs on the whole latent (3 ms); the expensive part only on rows 112-255 of 256.
GroupNorm layers average over the whole picture, so a plain crop shifts colours. We record each layer's mean and variance from 8 full decodes
spread over the same clip and reuse them ("clip_mean"). The upper face for the landmark network comes from the real crop.

**Development results** (`results/round3/p28_crop_decode.csv` holds the last run; 5 faces, 48 frames each, lower half, against full decode):
plain crop 21-42 dB (worst frame 17.7) = broken; clip_mean 48.6-57.7 dB (worst frame 36.0), 19.6 ms per frame against 36.6;
real-picture averages per frame 42-54 dB; own lower half + borrowed upper half: unstable (worst 19.8) and slower (29-35 ms) = dropped.
channels_last memory order: slower (41 ms). cudnn benchmark mode: no gain.

## Pass rules (written before the full-pipeline run)
Arms: `ref` = dub_fast as in doc 34; `crop` = crop decode; `crop16` = crop decode + landmarks in half precision. 32 clips, 5 faces (the P27 held-out list and windows).
1. Mouth/jaw picture before encoding, against ref: mean PSNR >= 45 dB, and no frame below 35 dB.
2. LSE-C minus ref: lower 95 % bound (bootstrap over faces, then clips) above -0.10.
3. Total warm time for the 10 s clip at least 25 % lower than ref (median of 5, arms alternating, clock and temperature logged).
"Real time" may only be said if the median 10 s clip takes under 10 s.
This is an equivalence check of an engineering change, so no separate design audit was done (rule 17 not followed; recorded here).

## Results, 32 clips (`results/round3/p28_picture.csv`)

| Arm | Mouth/jaw PSNR, mean of clips | Lowest clip mean | Worst single frame | Rule 1 |
|---|---|---|---|---|
| crop | 51.2 dB | 41.9 | 29.4 | **failed** (worst frame below 35) |
| crop16 | 50.2 dB | 40.6 | 29.0 | **failed** |

All frames below 35 dB are on one face (en_omar); the other four faces have worst frames of 41.3 dB or better.
Diagnosis (`harness/product/speed/diagnose_crop.py`, en_omar_0, en_omar_4 and two easy clips): the decoder alone stays at 33.8 dB or better, taking averages from
more frames of the clip hardly helps, and mouth points move 1.1 px at most in that test. In the difference pictures for en_omar_4 the change sits on the striped shirt
collar beside the jaw: a slightly different jaw bend moves fine stripes. I could not see it by eye in the four frames I looked at. en_omar_0's worst frame was not traced.
This is an explanation after the fact; the rule stands as failed, so `--vae full` remains the default.

Sync (rule 2), 32 clips: crop - ref = +0.02 (-0.02..0.10), crop16 - ref = -0.01 (-0.07..0.09): both met.
Speed (rule 3), 10 s clip, warm, 5 runs each in rotating order, every run started at 65 C or below (`results/round3/p28_timing.jsonl`):
full 15.97 s (15.9-16.2), crop 12.10 s (-24.2 %: just misses the 25 % rule), crop16 10.92 s (-31.6 %: met). 3 s clip, one run each: 5.2, 4.5, 4.1 s.

**Verdict:** no arm meets all three rules (rule 1 failed for both), so the default stays `full`. crop16 is 32 % faster with sync unchanged and is available with
`--vae crop --lm flip16`. It is NOT real time (10.9 s for 10 s). To adopt it, the picture difference on en_omar needs an eye check with its own rule written first.
