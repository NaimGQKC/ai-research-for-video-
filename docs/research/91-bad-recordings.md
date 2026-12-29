# 91. People without a good microphone (29 December 2026)
**The owner:** some people do not have the right set-up for audio or video. The app must stay hands-off.

## Trial 42, written before any take: how bad may the voice sample be?
Sample: the owner's lively English recording (17 s), made worse on purpose. 10 English lines, 3 random starts, 30 takes a way, present model.
| way | sample |
|---|---|
| clean | as it is |
| n15, n5 | crowd-like noise added, 15 and 5 dB below the voice |
| echo | a hard empty room (0.7 s of echo) |
| phone | 24 kbit/s mp3 with the highs cut at 3.4 kHz |
| n5fix, echofix | the same, after the free noise filter in ffmpeg (afftdn) |

Measures: words right, likeness to clean other recordings of the owner, noise in the pauses of the finished line.
**A fault counts as harmful** when words right fall by 3 or more of 30, or likeness falls by more than 0.05 with the whole 95 % interval below zero. **A repair is used** only if it wins back at least half of the lost likeness and loses no words.
Use: the app then checks the clip when it arrives and says in plain words what is wrong, or repairs it by itself.
