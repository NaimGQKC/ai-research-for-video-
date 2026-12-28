# 89. Parts you can swap (29 December 2026)
The owner: people who like to tune should be able to trade time for quality, use a service they already pay for (ElevenLabs), and there could be a heavier and a lighter version for strong and weak machines.

## What story.json understands now
| `"voice"` | who speaks | cost | checked how |
|---|---|---|---|
| nothing, or `{"by": "ours"}` | Qwen3-TTS on the own machine | free | as before |
| `{"by": "elevenlabs", "voice_id": "..."}` | the person's own ElevenLabs account (`eleven_v4` by default) | their credits, 2 takes a line | words, pauses, liveliest take; no likeness gate, since the clone was made from other recordings |
| `{"by": "me", "file": "..."}` | the person, reading the text once (at most 28 s) | free, no voice model | words against the script, cut into lines by itself |

| `"level"` | good takes a line | opening line | lip passes |
|---|---|---|---|
| `light` | 1 | 4 tries | 3 |
| `normal` | 4 | 12 tries (English) | 4 |
| `best` | 8 | 12 tries (English) | 4 |

Changing the voice or the level makes the lines again. `say_as` in a scene gives ElevenLabs stage directions such as [excited]; the captions keep the clean line. Code: `harness/product/social/voice_other.py`, `voice_lines.py`, `make.py`, `lips.py`.

**Keys:** the ElevenLabs key is read from the environment variable `ELEVENLABS_API_KEY`, never from the story, and never written to a file or a log. The person makes the clone on ElevenLabs' own site, which checks that they are the speaker. Only the text of the lines is sent.

## Tests
- **ElevenLabs, against a stand-in server on this laptop, not the real service** (no account): 12 takes, one answer "too busy" repeated, a wrong key ends with a clear message and the key blanked out, no key at all is refused at once, stage directions reach the server and not the captions, the key is in no file. Whether the real service sounds better with the owner's voice is unknown until someone with an account tries it.
- **Own recording:** four finished lines joined with pauses of 0.25 s and cut again: all words right, no word lost, line lengths 2.78, 6.00, 5.24, 2.42 s against 2.96, 5.76, 4.96, 1.92 (the pauses go to one side or the other). Not yet tried with a real reading.

## Why ElevenLabs is good, as far as it is public
- Their instant clone works like ours: the recording is an example while speaking, nothing is trained. Their own guide says a clone from calm speech may sound different when it should show strong emotion.
- Their professional clone changes the model itself with about 30 minutes of clean recordings and needs a bigger plan.
- `eleven_v4` is their newest and by their words most expressive model. Nothing public was found on the training data or the size, so "more and better labelled data" stays a guess.
Sources: elevenlabs.io/docs/eleven-api/concepts/voice-cloning, elevenlabs.io/docs/overview/models, elevenlabs.io/docs/api-reference/text-to-dialogue/convert.
