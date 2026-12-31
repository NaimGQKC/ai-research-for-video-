# The engine on Linux, for a rented graphics card (started 31 December 2026)

Built and tried in WSL (Ubuntu 24.04) on the laptop, so nothing is rented until it works. Same card as on Windows (RTX 2080 Super, 8 GB).

## Voice: works
`harness/cloud/setup_voice.sh` fetches audio.cpp 0.9.8 (the version used on Windows), ready-made for Linux with CUDA 12.8. Nothing is compiled; one NVIDIA library (libnccl) comes from PyPI.

Timing with `harness/cloud/voice_time.py`: same model file (`qwen3-tts-q6k.gguf`), a computer-made reference voice, one seed per line, one run each.

| 30 lines | Windows | Linux (WSL) |
|---|---|---|
| program ready | 2.8 s | 8.3 s |
| all 30 lines | 57.8 s | 64.3 s |
| lines in which the checker (Whisper small) heard another word | 4 | 6 |
| words, of 321 | 6 | 9 |

- About the same, not identical: the two do not draw the same takes from the same seed. Most "wrong words" are sound-alikes (roles for rolls), and three lines were heard wrong on both.
- 30 lines and one seed cannot show a difference of 2 lines. The app's own word check (which retries a bad take) runs on top either way.
- Not tried: the excited voice, Spanish, the lighter settings, a rented card.

## Still to do
1. Mouth model (LatentSync 1.6, Python): environment, weights, one clip, compare with Windows.
2. Face finding, pasting, pictures, captions (node, ffmpeg).
3. The writer (llama.cpp for Linux) and picture search.
4. The Windows-only lines (file locks, keeping a program's children, notices): about 27, in `harness/product/connector` and two other files.
5. A worker that takes one job at a time from the website.
6. One rented card, timed. Costs money: only with the owner's yes.
