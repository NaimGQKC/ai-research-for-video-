# Talking videos of yourself, made on your own computer

One clip of you, filmed once. After that: a sentence in, a finished vertical video out (20 to 30 seconds), with your own face and voice, captions, drawings and sound.

It is not made for one trade. A baker, a dentist, a coach or an estate agent use the same tool; two examples are in [`harness/product/examples`](harness/product/examples).

This repository is two things: a **tool** and the **research** behind it, failures included. It is a research project, not a finished app.

## What it does
1. **Script.** Your own AI (Claude or any program that speaks MCP) finds facts and writes the words. This tool checks them: no number without a source, spoken language, a turn in the story, about half the time your face.
2. **Pictures.** The tool decides by itself when your face is shown and when a drawing or a free photo. That also saves work: only the seconds with your face need the heavy lip step.
3. **Voice.** Your voice, copied from a short sample. It makes several takes, throws out the ones with wrong words or a strange voice, and keeps the liveliest.
4. **Lips.** Your real clip, with new lips for the new words.
5. **Edit.** Captions word by word, drawings, sound, text for the post.
6. **Change one line.** Only that line is made again.
7. **Fix one moment.** A face that looks wrong for a second: cover it with a card, or draw only that bit again. The voice is not touched. ([`fix.py`](harness/product/social/fix.py); a redraw of 1.4 s took under 3 minutes on the test laptop)
8. **You choose how much face.** From 5 seconds up (`face_seconds`). The face is the slow part: with a graphics card about half a minute of computing per second of face, without one about 17 minutes. ([`facetime.py`](harness/product/social/facetime.py))

English and Spanish (Spain).

## What it needs
Measured on one laptop only: Windows 11, NVIDIA RTX 2080 Super with 8 GB, 32 GB of memory. A finished video of about 25 seconds takes 11 to 15 minutes there, much of it cooling breaks. The lip step uses about 3 GB of graphics memory, the highest we saw in the whole chain is 4.5 GB.

**No simple install yet.** There is no installer and no list of downloads. The folders can be changed: [`tv_paths.py`](harness/product/tv_paths.py) prints where the tool looks for everything and what is missing. Older research scripts still contain folders of the author's laptop.

## Parts you can swap
| Part | Now | Where | How to change it |
|---|---|---|---|
| Voice | Qwen3-TTS 1.7B (Apache 2.0) | [`voice_lines.py`](harness/product/social/voice_lines.py) | `"voice"` in `story.json`: `elevenlabs` (your own account; written, not yet tried with a real one) or `me` (your own recording) |
| Another voice model | | class `Server` in the same file | give it `__enter__`, `__exit__` and `__call__(text, out_file, seed)`; checks and choice of takes stay the same |
| Speed or quality | `normal` | `"level"` in `story.json` | `light` (fewer takes), `normal`, `best` (more takes; 4 lip passes with a graphics card, otherwise 2 and smoothing) |
| Lips | LatentSync 1.6 (code Apache 2.0, weights OpenRAIL++), made smaller | [`lips.py`](harness/product/social/lips.py) | `"passes"` (1 to 4) and `"smooth"` (true or false) in `story.json`; left out, the app picks what suits the computer |
| Script rules | | [`story.py`](harness/product/social/story.py), [`write.py`](harness/product/social/write.py) | every rule says whether it rests on evidence, on a guess or on taste |
| Face or picture | half and half | [`shots.py`](harness/product/social/shots.py) | plain rules, no AI |
| Drawings, captions, colours | | [`overlay.html`](harness/product/social/overlay.html) | plain HTML and JavaScript, one function a drawing |
| Pictures on word cards | 127 clear words, English and Spanish, with Microsoft's Fluent Emoji (MIT) | [`icons.txt`](harness/product/social/icons.txt) | add a line with the words of your trade |
| Your AI | any MCP client | [`connector/server.py`](harness/product/connector/server.py) | six actions; `connector/call.py` runs them without an AI |

`story.json` is the whole video in one file: words, shots, voice, level. `make.py FOLDER` turns it into the video and skips every step that is already done.

## Research
- [`docs/RESEARCH_REPORT.md`](docs/RESEARCH_REPORT.md): results, claims and withdrawn claims
- [`docs/JOURNAL.md`](docs/JOURNAL.md): what happened, day by day
- [`docs/RESEARCH_RULES.md`](docs/RESEARCH_RULES.md): how a test must be done here (pass rule written first, controls, failures kept)
- [`docs/research`](docs/research): one file for each question
- [`results/ledger.csv`](results/ledger.csv): one row for each run

Most verdicts "by eye" and "by ear" come from one person. Take them as that.

## Rules for faces and voices
Only use the face and voice of somebody who said yes to it. Say that a video was made with AI: many platforms and the law in the EU ask for it. The tool does not add that label by itself yet.

Some programs used for *measuring* (SyncNet, DWPose, InsightFace) are for research only and are not part of the video tool. The licences of the parts are listed in [doc 71](docs/research/71-free-face-finder.md).

## Licence
None chosen yet. Until there is one, the code can be read here but the usual copyright holds.
