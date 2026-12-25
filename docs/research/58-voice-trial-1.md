# Voice trial 1: Qwen3-TTS 1.7B against CosyVoice3 (2026-12-25, 02:20)

The owner approved the downloads and copying their own voice, on this laptop only. Recordings, copies and answer keys stay outside the repository.

- Program: audio.cpp v0.9.8 (CUDA 12.4 build, run on the processor); all files matched their published checksums. The separate "cpu" build crashes on this processor (illegal instruction); the CUDA build picks the right processor code by itself.
- Models: Qwen3-TTS 1.7B Base Q8 (2.70 GB), CosyVoice3 Q8 (2.26 GB). One seed (11).
- Sample of the owner: 12 s of **English** speech with its transcript. So Spanish and French are cross-language copies. CosyVoice3 was used in its cross-language mode there, without transcript.
- One script of four sentences per language (`harness/overnight/voice_try.sh`).

| | Qwen EN | Cosy EN | Qwen ES | Cosy ES | Qwen FR | Cosy FR |
|---|---|---|---|---|---|---|
| sound length, s | 7.4 | 13.4 | 11.0 | 10.6 | 10.0 | 10.8 |
| time to make on the processor, s | 85 | 332 | 82 | 225 | 111 | 231 |

Times were taken while the graphics test and other checks ran, so they are upper values. Qwen was 2 to 4 times faster.
Words, by Whisper small: all as written, except CosyVoice3 Spanish "mira al barrio / al precio" for "el", and the last French word unclear in both. Whisper small makes mistakes itself; a listener decides.
Owner's blind A/B: sent 02:21, one video per language. **English is not fully blind:** the owner had been told that CosyVoice's English is slower. One script and one take: a first impression, no claim.

## Owner's answer (02:36) and key
English: A = Qwen, B = CosyVoice. Both "kind of proper"; the owner's own intonation is a bit weak in both. Spanish: A = CosyVoice, voice is there but Mexican accent; B = Qwen, "horrible", an English person speaking Spanish. French: A = Qwen, B = CosyVoice, both sound proper, the owner does not hear themself in either.
Reading: with an English sample, copying into Spanish fails on accent in both models. A Spanish sample would be needed; not tested. **Decision by the owner: English only for now.** For English, Qwen goes on: no clear preference by ear, 4 times faster here (85 against 332 s, one take).

## Trial 2: does a livelier sample give a livelier copy? (rules, 02:45, before listening)
The owner finds their own intonation weak in the copy. Measured pitch movement (10 to 90 % range, in semitones; one take each): real, calm sample 4.4; real, lively part of the same recording 6.0; Qwen copy 3.2; CosyVoice copy 4.7. So for Qwen the ear and the number agree.
Test: Qwen only, English, one hook of about 8 s, seeds 11 and 12, `harness/overnight/voice_ref.sh`. Only the sample changes: the calm 12 s used so far, or 17 s of the lively part. (Length differs too, so a win cannot be put down to liveliness alone.) The lively sample goes on if the owner prefers it blind in both pairs, and the words are right. Pitch movement is reported, not decisive.

**Made 02:46, sent blind** (two pairs, keys outside the repository). Words right in all four (Whisper small). 56 to 69 s on the processor per 8 s hook.

| | calm, seed 11 | lively, 11 | calm, 12 | lively, 12 |
|---|---|---|---|---|
| pitch movement, semitones | 5.9 | 6.1 | 5.3 | 6.8 |

The calm sample gave 3.2 with the first script and 5.3 to 5.9 with this one. So **the script seems to matter at least as much as the sample**: a hook with a surprise and a question moves more than a flat list. One script each, so only a hint.

## Trial 2, answers (2026-12-25, evening): one each, the lively sample is not taken
Pair 11: the calm sample won ("really good", closer to the real voice; the lively one "more aggressive" and without the owner's slightly thin way of speaking). Pair 12: the lively sample won ("quite on point"), the calm one was "really bad". The rule asked for both pairs, so the calm sample stays.
**What it does show:** the same sample, script and model gave one "really good" and one "really bad" take, only the seed differs. Take-to-take luck looks larger than the choice of sample. So the next step is to make several takes and pick the best, first by the owner's ear, then by a measure that agrees with it. Two pairs, one listener, no claim.

## Trial 3: how much do takes differ? (written before making them, 2026-12-25)
Calm sample, same script, model and settings as trial 2; seeds 13 to 18, six new takes, plus the two known ones (11 "really good", 12 "really bad"). The owner listens to a few and names the best and any bad one. Then check whether pitch movement, speed or closeness to the real voice agrees with the ear. Two known answers are too few to choose a measure now. One script, one listener, no claim.

**Made and sent (2026-12-25), answers open.** Six takes, 56 to 67 s each on the processor (with a video job on the graphics card). All words right in all six (Whisper small).
| seed | 11 (good) | 12 (bad) | 13 | 14 | 15 | 16 | 17 | 18 | real voice |
|---|---|---|---|---|---|---|---|---|---|
| length, s | 7.8 | 8.8 | 8.0 | 7.8 | 10.2 | 9.6 | 8.6 | 9.4 | |
| middle pitch, Hz | 104 | **121** | 109 | 107 | 109 | **147** | 111 | 104 | 106 |

**Guess written before the owner listens:** a take is bad when its middle pitch lies more than 10 % from the real voice (only seed 16 here). If the owner calls exactly that one bad, pitch is worth testing as an automatic filter on new takes. If they call others bad, or not this one, the guess is dropped. (Pitch movement measured again here with another tool gives other values than in trial 2; not used.)
