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

## Mouth model: works
`harness/cloud/setup_mouth.sh` builds Python 3.10 with the versions used on Windows (torch 2.4.1, CUDA 12.1) without root. About 6 GB of downloads from NVIDIA and PyPI; the first try timed out, hence the long timeout.

The same 4 s of face (102 frames), the app's own drawing program, 4 passes, no stored per-person cache, one run each:

| | Windows | Linux (WSL) |
|---|---|---|
| drawing time | 157 s | 132 s |
| most card memory reserved | 3.3 GB | 3.3 GB |

- Pictures: identical by eye. Not identical bit for bit: on 36 of 102 frames the face is cut out up to 6 pixels differently (cause not looked into; the face finder or video decoding are the candidates). The typical frame differs by 0.3 of 255.
- One run each, so "Linux is faster" is not shown; only that it is not slower.
- One change in the code: the drawing program looked for its work folder through a Windows-only variable.
- Not run on Linux: pasting the mouth back, learning a new person, the stored cache, the lighter settings.

## Captions and graphics: works
`harness/cloud/setup_captions.sh`: Google's headless browser, three system libraries unpacked into our own folder, and a ready-made ffmpeg. One change: `overlay.mjs` takes the browser's path from `TV_BROWSER`. The same 399-frame caption layer: same by eye (two frames compared, mean difference under 0.4 of 255); 38 s on Linux, 47 s on Windows while the card was busy, so no speed claim.

## The website's screens on the real engine (on the laptop)
`app.py --screens <the website's public folder>` serves those screens with `web_engine.js` in place of the pretend engine. Through them, one 8 s video was written, given pictures, made and watched. Not tried: filming a new person, a change made from there, the Spanish page. No accounts yet: whoever uses the computer counts as signed in, so this is not for the internet.

## Still to do
1. Face finding for a new person, pasting, pictures, captions (node, ffmpeg).
2. The writer (llama.cpp for Linux) and picture search.
3. The Windows-only lines (file locks, keeping a program's children, notices): about 27, in `harness/product/connector` and two other files.
4. A worker that takes one job at a time from the website.
5. One rented card, timed. Costs money: only with the owner's yes.
