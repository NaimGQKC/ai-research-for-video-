# 49 - Who can run this? Laptop, ordinary laptop, phone (2026-12-24)

Method: LatentSync 1.6, 512 px, 20 passes, moving borders. **Measured only on the RTX 2080 Super (8 GB). Everything else is worked out on paper.**

## Measured here
- 14.5 s of video: 28 min (1,404 s of 1,593 s in the main network). 17 s of video: 32 min. Preparation: 17 min once per source video.
- The card works about 63 % of the time (90 samples, one per second); the rest is cooling pauses. Good cooling alone would give about 1.6 times the speed.
- Memory on the card 4.1 GB (4.6 GB reserved). Model files 5.5 GB, plus 5.5 GB for MuseTalk's folder, which only the preparation step uses. Main network in half precision: 2.4 GB.

## Worked out
Each video frame costs 20 passes x 2 at a 64x64 latent: about one Stable Diffusion 1.5 picture, plus the motion layers. So published times for one 512x512, 20-step picture give a lower limit per frame.
| Device | Per frame | 14.5 s | 45 s | Basis |
|---|---|---|---|---|
| This laptop | 3.9 s | 28 min | about 1 h 45 with preparation | measured, last third estimated |
| MacBook M1 Pro | 26 s | 2.6 h | 8 h | 1.30 s per step (github.com/STATWORX/stable-diffusion) |
| Strong phone, 2023 | 12 to 15 s | 1.2 to 1.5 h | 3.8 to 4.7 h | Google under 12 s, Qualcomm under 15 s per picture |
| Laptop without a graphics card | - | a day or two | several days | our processor test: 3 s at 5 passes took about 1 h on 8 cores; ordinary laptops 2 to 3 times slower (guess) |
Phones: without heat, which will slow them, and without the motion layers. Memory (4 GB) is also tight.

## Room to improve (none of it tested by us yet)
- Face on screen 40 % of the time: 2.5 times less work.
- DeepCache: 1.9 times on a similar model, smoothness got worse. 10 passes with a better solver: about 40 % faster, one user's report.
- For phones: a one-pass model such as MuseTalk is about 20 times less work, with a blurrier mouth.
