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

## Trial 42, result: noise and echo hurt, and the free filter does not repair them
| way | words | likeness | minus clean (95 %) | verdict |
|---|---|---|---|---|
| clean | 29/30 | 0.801 | | |
| phone (narrow, 24 kbit/s) | 29/30 | 0.749 | -0.052 (-0.069 to -0.035) | harmful, just over the line |
| n15 (some noise) | 25/30 | 0.744 | -0.057 (-0.081 to -0.027) | harmful |
| n5 (loud noise) | 25/30 | 0.673 | -0.128 (-0.160 to -0.101) | harmful |
| echo (hard empty room) | 26/30 | 0.619 | -0.183 (-0.217 to -0.153) | harmful, the worst |
| n5fix | 26/30 | 0.652 | -0.149 (-0.179 to -0.126) | **repair fails** |
| echofix | 22/30 | 0.546 | -0.255 (-0.305 to -0.210) | **repair fails, worse than the echo** |

What follows: check the recording when it arrives and say it in plain words ("there is an echo, record again in a room with curtains or outside"). Do not clean silently with this filter.
Limits: one voice, damage made by computer, one noise and one echo. Part of the lost likeness may be the noise that the copy also makes, not the voice itself. A trained cleaner was not tried.
