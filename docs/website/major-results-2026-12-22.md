# Talking-head video on one laptop: main results so far

*22 December 2026. Research in progress.*

We take a real video of a person and redraw the mouth to match new speech, in English or Spanish. Everything runs on one gaming laptop with an older graphics card (RTX 2080 Super, 8 GB of graphics memory), with free, openly available models and no money spent.

## Ready-to-paste summary

> On a single 8 GB laptop, with free models and no training, a 10-second Full HD lip-dubbed clip now takes about 50 seconds to make, once the models are loaded and the face has been prepared (our first full version took about 4 minutes, preparation included). We also found why pasting only the mouth loses lip-sync when the words change (the jaw keeps moving to the old speech), and a cheap fix that wins back about half of that loss while keeping the person's real skin. It is not real time yet, and the results are early.

## Speed

| Job | Earlier | Now | What to know |
|---|---|---|---|
| 10-second Full HD clip, face already prepared | 240 s (our first full version, 18 Dec) | about 50 s typical (23 to 83 s over 8 runs) | Not like for like: 240 s included preparing the face (106 s) and loading models (12 s). Without those, about 120 s then against about 50 s now |
| 3-second sentence, jaw-fix pipeline | about 56 s (before saving the file) | 8 to 10 s (file saved) | Same laptop, same morning, both our own code |
| Preparing a new face (once) | every clip | about 2 minutes, once | |

- Loading the models takes about 2 minutes at the start of a session (the laptop's processor was running slowly on the day we measured).
- **Not real time.** The best run was 2.3 times slower than the length of the clip.
- These are speed-ups of our own pipeline. We have not compared against other tools' published speeds.

## Memory

| Model | Earlier | Now | What to know |
|---|---|---|---|
| LatentSync 1.5 | 6.7 GB, 20 refinement passes | 2.2 GB, 5 passes | Same automatic sync and lip-closing scores, 10 sentences, one face; not compared by eye |
| Our MuseTalk pipeline | 7.4 GB | 5.7 to 6.2 GB while generating | Preparing a new face peaks at 6.7 GB |

## Quality and lip-sync

Scores here are from SyncNet, an automatic lip-sync judge (higher is better). It is a stand-in, not a person.

| Finding | Number | How much to trust it |
|---|---|---|
| Pasting only the mouth onto the real video looks cleaner than MuseTalk's usual paste | Preferred by eye in an early test | 2 clear comparisons, one rater, original speech |
| ...but with NEW words it loses lip-sync score | 1.28 points (36 of 36 sentences) | One presenter |
| The cause is the words not matching the footage, not the computer voice | Gap 0.11 with matching words, 1.42 with mismatched, same real voice | One presenter, 20 samples |
| Adding the model's jaw back recovers the loss | 77 % (range 70 to 84 %) | 8 new faces, 360 clips; chin skin gets smoother |
| Bending the real chin to follow the new speech keeps the real skin | recovers 50 % (range 36 to 64 %); first version 33 % | 8 new faces |
| Blind eye test of that chin fix | Beat the mouth-only paste 5 of 5 times; beat the usual paste 3 of 5 | One outside reviewer, 5 rankable clips: a hint only |
| Clips that no version could handle | 3 of 8 | Microphone across the mouth, beard, soft side-on footage |

## What did not work

- Training the model further on one person did not beat the untouched model by eye; one version learned a shortcut that fooled our test.
- Shifting the audio by 40 ms fixed the measured lag but lowered the lip-sync score.
- Exaggerating the mouth movement damaged lips and teeth.
- Removing random noise inside the model changed nothing.
- A sharpness score we used could be gamed: a random real mouth scored higher than the matched one.

## Limits

- It needs footage that suits it: face towards the camera, sharp, nothing across the mouth.
- Mostly one human rater at a time, and small numbers of clips.
- Tested on one laptop only; nothing tested on phones.
- Neither the mouth-only paste nor the chin bending is a new invention; both are known techniques. What we add is the measurements, the controls and the negative results.
- Research only: some of the face-detection parts are not licensed for commercial use.

*Sources inside the project: `docs/RESEARCH_REPORT.md` and the test notes 07, 14, 17 to 34 in `docs/research/`.*
