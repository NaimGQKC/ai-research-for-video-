# Time and memory for a 10-second clip at current quality (2026-12-18, measured)

Setup: RTX 2080 Super 8 GB, MuseTalk 1.5 fp16, 1080p source (10 s = 250 frames at 25 fps), English TTS audio, one run each, one person. Script `harness/product/tight_inference.py` (`--official` = MuseTalk's own paste-back). Raw numbers in `results/round3/p9_timing.csv`.

| Stage | Our tight paste (s) | MuseTalk's own paste (s) |
|---|---|---|
| Load models (once per session) | 11.6 | 9.1 |
| Extract frames | 9.6 | 10.3 |
| Audio features | 3.9 | 4.0 |
| Face landmarks and boxes (every frame) | 96.0 | 97.1 |
| VAE encode of the faces | 9.7 | 9.9 |
| **The neural core (UNet + decode), 250 frames** | **16.9** | **17.4** |
| Paste back at 1080p | 82.7 | 66.0 |
| Encode video | 9.7 | 9.8 |
| **Total** | **240** | **224** |

Peak GPU memory 7.4 GB (fits 8 GB, little room).

## Reading
- Our quality recipe costs about **16 s more** than MuseTalk's own paste-back (7 %), for 10 s of video.
- **The neural core is only 17 s (7 % of the total).** About 93 % is surrounding work that is not optimised yet.
- Cacheable per person (do once per client footage, not per script): landmarks and boxes (96 s) and VAE encode (10 s) = 106 s, plus frame extraction (10 s).
- Obvious saving without any research: the paste-back works on whole 1080p float images and runs DWPose on every generated crop; doing it on the face region only (and batching) should cut a large part of the 83 s. Encoding can use the GPU encoder.
- **Projection, not measured:** per script for a returning client (cache hit), about audio 4 + core 17 + paste back (about 15-25 after optimising) + encode 10 = **about 45-55 s for 10 s of video** on this laptop. Real time (10 s) would need a faster core and a leaner paste-back and encode.
- Not measured: CPU only (earlier: LatentSync 1.5 took ~13 min for 3 s on CPU; MuseTalk's UNet on CPU measured earlier in `results/cpu_unet_bench.csv`), phone-class hardware, quality at lower precision or smaller resolution.

## Second run, 5.5 s clip (same day, later) - throttled laptop
5.5 s (137 frames): tight 277.6 s total, official 273.4 s. Core UNet+decode 28.6 s / 29.2 s, landmarks 146 s / 151 s, paste-back 51 s / 42 s. **Slower than the 10 s run despite fewer frames**: the GPU was running at about 645 MHz when I checked right after (power/heat throttling, as noted in CLAUDE.md), so treat this run as a throttled-laptop number and the 10 s run (240 s) as the normal one. Lesson: timings are only comparable at the same clock; the speed phase must record GPU clock and temperature with every run.
