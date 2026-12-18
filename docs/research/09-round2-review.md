# Round 2 review: what ran on the night of 2026-12-18, in plain words

Everything here is one person's footage (the stock face), one run per test, no repeats. Numbers show direction, not proof. Full details: end of `docs/JOURNAL.md`; raw numbers: `results/round2/`.

## 1. What we were asking
Can we teach the small model (MuseTalk) to do better lips on our own footage, on a laptop? Earlier, our first fine-tune "cheated": it guessed the mouth from the shape of the crop instead of listening to the audio. Round 2 tried fixes.

## 2. What you need to watch (10 minutes)
**Two clips** (sent to you): `compare_en_on_en.mp4` (English speech) and `compare_es_on_es.mp4` (Spanish). Each shows 4 versions side by side, numbered 1-4, in secret order. The key is in `ai-video-work\review\sbs\KEY_private.csv`: **do not open it until you have judged.**
For each clip, write down:
1. Which number has the best lips (sync + shape)?
2. Which has the worst?
3. Which mouth looks blurriest or smeared?
4. Any with strange teeth?
The four versions are: untrained MuseTalk, E3, E5, E4 (below).

**Optional, timing clips** in `ai-video-work\review\offset` (`en_A-D`, `es_A-D`): the same video with the sound shifted a little earlier or later. For each language, which one looks most in sync, and which still looks fine? Key: `KEY_private.csv` in that folder. This tells us how much slack we have when hiding timing errors.

## 3. The versions and what the numbers said
How to read the scores: "follows speech" = how well the mouth opening matches the new audio (1 = perfect). "Copies old footage" = how much it just repeats the original video's mouth instead (0 = good). "Mouth detail" = sharpness of the mouth against the real video (higher = sharper; real video = 1).

| Version | What it is | Follows speech | Copies old footage | Mouth detail |
|---|---|---|---|---|
| Untrained | MuseTalk as downloaded | 0.69 | 0.02 | 0.15 |
| **E3** | Fine-tuned with a crop that does not show the chin | 0.72 | 0.08 | 0.11 |
| **E5** | Same as E3 but learns the mouth first | 0.73 | 0.07 | 0.11 |
| **E4** | E3 plus a lip-sync "judge" that scores sync during training | **0.76** | 0.05 | **0.09** |

What it means:
- **The old cheat is fixed.** With the wrong audio, E3/E4/E5 now score about zero, so they do listen to the audio. (First fine-tune: 0.30.)
- **E3: small gain, blurrier mouth.** Marginal.
- **E5: same as E3.** The "mouth first" idea did not help.
- **E4 is best at following speech and keeps the mouth opening at natural size**, but has the blurriest mouth. So the judge fixes timing and movement, not sharpness.
- E4 had to use a smaller batch (batch 4 needs 8.3 GB and ran 14 times slower), so it is not an exactly fair comparison.
- Your eyes decide. A better score with a blurrier mouth may still look worse.

## 4. The other tests
- **Physio-style sentences** (12 clips, untouched MuseTalk, English and Spanish, normal and 20% slower speech): lip closure varied from sentence to sentence as much as any effect. Slower speech did not help consistently. **Inconclusive**: it needs many more sentences.
- **Audio-only mouth-opening model:** with 1 minute of footage it reaches 0.55; at about 8 minutes it levels off at 0.75. Two minutes already equals untrained MuseTalk. So a tiny model can learn a person's mouth movement from little footage (opening only, not teeth or shape).

## 5. What was not tested
Reference-picture choice, shot size (face smaller on screen), a personal mouth restorer, a mouth-zoom retrain, a "taste model" trained on your ratings, a bigger physio sentence set. Nothing new starts without your go.

## 6. Things that went wrong (cost time, changed no result)
Four setup bugs (Windows path style, a loop eating its own input, a character that crashed the log, a missing import path), each fixed and rerun. The laptop's GPU reached 87 C often; the guard froze jobs until it cooled. No damage.

## 7. What your review decides
- If any of 2-4 looks clearly better than 1, fine-tuning is worth pushing (likely the E4 route plus a way to fix the blur).
- If all four look the same or worse, the next bet is the mouth restorer or mouth-zoom retrain, not more of this training.
