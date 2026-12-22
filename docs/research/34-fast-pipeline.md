# 34 - Fast pipeline with the jaw warp (2026-12-22)

Code: `harness/product/dub_fast.py` (new). Check: `harness/eval/verify_dub_fast.py`. Numbers: `results/round3/dub_fast_verify.json`, `dub_fast_verify_jit.json`, `dub_fast_timing.jsonl`.
Recipe = `tight_batch_v2.py` arm s7 (tight mouth paste, margin 7, jaw warp, upper lip held, constant movement removed). One presenter (`en_driver.mp4`, 1920x1080, 25 fps, 15 s). Output is full size.

Run from the MuseTalk folder:

    python dub_fast.py VIDEO.mp4 AUDIO.wav OUT.mp4
    python dub_fast.py VIDEO.mp4 --jobs JOBS.tsv      (wav, out[, seconds]; models stay loaded)

## Short answer

- Same picture as the reference (details below).
- A 3 s sentence with the person cached and models loaded: **about 8-10 s**. A 10 s clip: **23 to 83 s over 8 warm runs, median about 50 s** on this laptop today (about 42 s of script time in a freshly started process). Not real time.
- From a cold start: 2 minutes of loading first, plus 2 minutes once for a new person.
- The laptop's processor was running slowly all day (see "Machine state"), so these are not the machine's best numbers.

## What changed to make it faster

1. Once per person, saved to disk: face boxes, real landmarks, VAE latents, real-crop landmarks, warp blend weights (220 MB for 15 s of footage).
2. One landmark pass per generated frame, batched; the mirrored ("flip test") pass goes in the same batch.
3. Warp field computed on the GPU for all frames at once; only the rectangle that moves is resampled.
4. Paste arithmetic only inside the rectangle it changes.
5. UNet batch 16 (its time is mostly per call: batch 8 and batch 16 took the same 265 ms per call); in server mode the UNet, VAE decoder and landmark network are traced (kernel fusion off: compiling it took minutes).
6. Warp and paste in 6 threads, frames decoded in the background, one NVENC encode with audio (no temporary file).

## Does it make the same picture?

### A. Exact port (UNet batch 8, not traced), 6 sentences x 75 frames, before encoding, full size

PSNR in dB (higher = closer; above about 50 is invisible). "Mouth/jaw" = box around the mouth and jaw points.

| Compared with the reference functions | all pixels | mouth/jaw | mouth/jaw, worst frame | largest pixel difference (0-255) |
|---|---|---|---|---|
| `--lm flip` (default) | 78.2-80.7 | 63.9-66.4 | 54.1 | 7-24, on about 0.1% of pixels |
| `--lm noflip` | 60.6-61.8 | 46.3-47.5 | 38.6 | 58-100, on about 1.5% of pixels |

The small remainder with flip: the VAE decoder itself varies by 1 grey level between runs, and a landmark then sometimes moves by one step (warp offsets differ by at most 0.94 px).
Tested apart from the generator: warp alone differs from `jaw_warp` by at most 1 grey level, warp + paste from `tight()` by at most 1.

### B. Server settings (UNet batch 16, traced), 4 sentences, same measure

| Compared with the reference functions | all pixels | mouth/jaw | mouth/jaw, worst frame | largest pixel difference (0-255) |
|---|---|---|---|---|
| `--lm flip`, traced | 75.5-77.4 | 61.2-63.1 | 49.0 | 11-55, on about 0.2% of pixels |

The generated mouths differ by up to 2-5 grey levels (rounding from the traced graph and the bigger batch), warp offsets by at most 0.91 px.

### C. The finished full-size mp4, shrunk to 640 px, against the stored `p24/s7_<id>.mp4`

| | all pixels | mouth/jaw |
|---|---|---|
| dub_fast, flip | 41.87-41.89 | 39.98-40.08 |
| dub_fast, noflip | 41.84-41.87 | 39.54-39.66 |
| Yardstick: reference frames put through the same full-size encode | 41.87-41.89 | 39.98-40.07 |
| Yardstick: reference frames at 640, not encoded | 38.8 | 37.6-37.7 |
| For scale: p24 m7 (no warp) against p24 s7 | 43.0-43.5 | 32.2-32.9 |

So the flip output is as close to p24 as the reference itself is. What is left is video compression.
Own enrolment (not the reference's cache): boxes identical on 377 of 377 frames, real landmarks identical, latents differ by 0.0003 on average (the VAE encoder samples at random); three such outputs for one sentence match p24 at 41.87 / 40.04-40.05.

### Intentional changes, with their effect

| Change | Effect |
|---|---|
| Encoder NVENC (cq 19) instead of x264 (crf 18) | Against the unencoded frames: 39.5 dB mouth/jaw, largest difference 15-18. In a separate test on 250 source frames: NVENC 39.6, x264 medium 38.9, x264 veryfast 38.4 dB; files 7.2, 5.0, 4.4 MB. `--encoder x264` is available. |
| UNet batch 16 and tracing | Table B |
| Landmarks in one bigger batch, warp on GPU, cropped warp/paste, 8-bit conversion on GPU | Within table A, flip row |
| Enrolment: VAE encode in batches with a fixed seed | New random draw, see "own enrolment" above |
| Enrolment: face detector runs on a 320 px copy (full size only if the landmark box is unusable) | Boxes identical on this footage. A frame with no face stops the run. |
| `--lm noflip` (not the default) | Table A. **No speed gain in the final version** (10 s warm: 40.0 s against 39.7 s), so there is no reason to use it. |

Landmarks, flip against noflip (full-size pixels): mouth 0.85 mean, 3.2 max; jaw 1.1 mean, 4.4 max. Warp offsets change by 0.53 px on average (max 3.1) against a mean offset of 5.6 px; correlation 0.996.

## Time

All: 1920x1080, `--lm flip`, NVENC, 6 threads. 10 s = 250 frames, audio made by joining two test sentences.

### Cold against warm (whole-process wall time where marked)

| Case | 3 s clip | 10 s clip |
|---|---|---|
| New person, new process | **267 s** (load 123, enrolment 115, script 23) | not run; expected about load + enrolment + the script time below |
| Person cached, new process | **162 s** (load 128, script 28) | **175 s** (load 125, script 43) |
| Person cached, models loaded (server) | **8.1 and 9.3 s** | **39.7, 82.5, 65.9 s** |
| First job of a server (includes first-time audio code) | 24.4 s | - |

Other server runs the same day: 3 s 8.4 and 10.5 s; 10 s 23.3, 40.0, 49, 52, 55 s.
Server start-up: 154 s (includes 29 s of tracing).

### Model loading (seconds)

Python and torch import 14, other libraries 40, UNet + VAE 38, DWPose 31, Whisper 1.

### Enrolment, once per footage (15 s, 377 frames; seconds)

Face boxes 44, full-frame landmarks 25, VAE encode 17, real-crop landmarks 12, decode 8, warp weights 5, face detector load 1.

### Per script, person cached (seconds; stages inside "GPU phase" run one after another)

| Stage | 3 s, new process | 3 s, warm | 10 s, new process | 10 s, warm, fastest run | 10 s, warm, first of a server | 10 s, warm, slowest run |
|---|---|---|---|---|---|---|
| Audio features (first call in a process imports code) | 14.7 | 0.08 | 13.9 | 0.10 | 0.10 | 0.10 |
| UNet | 3.3 | 1.3 | 6.9 | 4.4 | 5.0 | 22.6 |
| VAE decode | 3.2 | 2.8 | 10.0 | 9.5 | 9.6 | 14.8 |
| Landmarks, generated face | 2.2 | 1.1 | 5.6 | 3.8 | 4.1 | 20.3 |
| **GPU phase** | 8.7 | 5.2 | 22.5 | 17.7 | 18.7 | 57.8 |
| Warp field (GPU) | 0.15 | 0.07 | 0.34 | - | 0.23 | 1.6 |
| **Warp + paste + encode** (wall) | 2.4 | 2.4 | 4.3 | 4.9 | 20.1 | 22.2 |
| Script total | 26.2 | 8.1 | 41.5 | 23.3 | 39.7 | 82.5 |

(The "new process" columns are not traced; the warm ones are.)

### Before and after, same machine, same morning

The reference steps for one 3 s sentence (s7 only, warm, before encoding) took about 56 s: generation 7, landmarks 33-35, warp + paste 15-16 (step times in the verification log). dub_fast, warm, with encoding: 8-9 s. (`33-stage-profile.md` measured about 0.8 s per frame for the old stages.)

## Memory, temperature, clock

- Peak GPU memory, generation: 3.3 GB allocated, 5.7 GB reserved by torch; nvidia-smi up to 6.2 GB. Enrolment: 6.2 / 6.7 GB.
- An 8 GB card overflowing into system memory made things crawl twice during development (fixed: the cache is emptied after loading; tracing uses tiny batches).
- GPU temperature in the timing runs 46-73 C (highest seen today 74). The 87 C limit was never reached.
- GPU clock during generation: 300-1935 MHz, median 1400-1900.

## Machine state

- Laptop on mains, battery 100%, power plan "Performance". Windows reported the processor at **35% of its 2.3 GHz base clock**, also under an 8-process load test. CLAUDE.md notes this after a critical-battery sleep. A reboot may fix it; not tried.
- Other programs sometimes used the processor (Microsoft Defender, an Office helper for a few minutes, Malwarebytes). No other compute job was seen on the GPU.

## What is still the bottleneck

1. **Back-to-back long clips slow down 2x and more.** After a first 10 s clip, later ones often take 40-80 s. Processor time per warp/paste call grew 3-4x for the same work, so the processor itself runs slower; asking Windows not to throttle the process changed nothing. My guess is the laptop's power or heat limit. Cause not established.
2. **VAE decode** is the largest GPU item (38 ms per frame at best), then UNet (18), landmarks (15). Best measured total is about 93 ms per frame, so 2.3x off real time at best.
3. **The order of steps.** The warp removes the clip's average jaw movement, so warp and paste cannot start until every generated landmark exists. A fixed per-person average would let GPU and processor work at the same time. It would change the output, so it was not done.
4. **Cold start** (2 minutes), mostly importing Python libraries and building the models. Antivirus scanning may be part of it (not tested). Use the server mode.
5. **Enrolment** is dominated by the face detector's Python loop (44 s).

## Not verified

- No eye check and no SyncNet score on dub_fast outputs. The claim is only that the pixels match the reference.
- One presenter, one footage file, one resolution and frame rate. Picture checks used 3 s sentences; the 10 s clip was timed, not compared.
- Audio longer than the footage (playing it back and forth) was never run.
- x264 against NVENC by eye.
- Speed after a reboot, on a smaller card, or with other batch sizes than these.
- The new per-person cache is in `ai-video-work/dub_cache` by default; it is keyed on the video file's path, size and date, not on the code version. Delete it after changing enrolment code.
