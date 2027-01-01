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

## The website's screens on the real engine
`app.py --screens <the website's public folder>` serves those screens with `web_engine.js` in place of the pretend engine. Tried end to end on Windows and on Linux with a hidden browser: a new person from a film, the voice check (the sample plays), a script, pictures, a video, delete, forget. The Spanish page and a phone-size screen looked right on Windows. Not tried: recording with a camera, a change to a finished video. No accounts yet: whoever uses the computer counts as signed in, so this is not for the internet.

## The whole engine on Linux: works
`setup_mouth.sh`, `setup_captions.sh`, `setup_engine.sh` (one Python for all steps; Windows has two). Face finding, voice check, pasting, pictures, captions and the server all ran. What had to change:
- File locks, ending helper programs, program file names, starting a job that outlives the server, memory size: in `tv_paths.py` and six other files.
- The voice checker always opened the recording of the person the tool was built with, even for others. It would have crashed on anyone else's computer, Windows too. Fixed.
- The face points name their film by its full address; `store.py` points it to the new place when a person is restored.
- Two packages needed a pin or were missing: `mcp<2`, `onnxruntime`.

Not yet on Linux: the script writer (needs llama.cpp for Linux). Models were copied from the laptop; a rented computer needs a download script. No speed claim: the Linux videos were resumed after faults or not timed on their own.

## Keeping people and videos: `harness/cloud/store.py`
A server's or laptop's disk should be a working copy only. `keep`, `fetch`, `forget`, `drop`, `list`; the store is a folder or any S3-style service (`TV_STORE=s3://bucket`, keys only from the environment). With `TV_STORE` set the server saves a person when their voice is accepted and a video when it is finished, and deletes both from the store when the person deletes them. Tested: folder store end to end through the screens on Linux; S3 with a local stand-in (moto), not with a real service. On Windows the background video job does not inherit `TV_STORE`: storage is meant for the server.

Size, measured: one person (film, face points, voice) 68 MB; one 6 s video adds about 20 MB.

Prices as read on 1 January 2027 (check before paying):
| Service | Free | After that |
|---|---|---|
| [Cloudflare R2](https://developers.cloudflare.com/r2/pricing/) | 10 GB, no download fee | $0.015 per GB a month |
| [Supabase storage](https://supabase.com/pricing) | 1 GB | $25 a month plan with 100 GB |

At about 0.2 GB a person with a few videos, 1,000 people are about 200 GB: about $3 a month on R2.

## Still to do
1. A real storage account (the owner's choice and sign-up), and one test against it.
2. Accounts on the website and per-person separation on the server; database changes go through the website's builder.
3. A queue so one card takes one job at a time from many people (today: one computer's own queue).
4. Model download script, writer on Linux.
5. One rented card, timed. Costs money: only with the owner's yes.
