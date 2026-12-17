# Making talking-head video on a laptop

**AI Research Lab · Progress report · December 2026 · Work in progress**

## In short

We are testing whether a real video of a person can have its mouth redrawn to match new speech, convincingly, on ordinary hardware and without renting cloud graphics cards.

Today the answer is **not yet**. The video and the person's identity look good. The lips do not yet pass a demanding human eye. We now understand much better why, and we have two leads worth following.

## The question

Three things have to be right at once:

1. **Timing:** the lips move in step with the audio.
2. **Shape:** the mouth makes the right movements, for example closing fully on B, P and M.
3. **Detail:** the redrawn area keeps the sharpness and skin texture of the real video.

And it should run on modest hardware: our test machine is a laptop with an older graphics card (RTX 2080 Super, 8 GB of memory). The longer-term hope is a weak office laptop or a phone.

## What we tested

We used two freely available models that redraw only the mouth area of a real video:

- [MuseTalk 1.5](https://github.com/TMElyralab/MuseTalk), which draws the mouth in a single pass.
- [LatentSync 1.5 and 1.6](https://github.com/bytedance/LatentSync), which refine the picture over several passes.

The first tests used 10 short sentences, 5 in English and 5 in Spanish, spoken by a computer voice over one test face.

## How we measured

- **Sync score (SyncNet):** a standard automatic judge of whether lips and sound match.
- **Lip closing:** our own experimental measure of how far the lips close on B, P and M, compared with real speakers.
- **Sharpness:** fine detail in the generated video compared with the real footage.
- **Human eye:** one internal rater, not blind. A proper blind test with several people is still to be done.

Automatic scores are stand-ins. Where they disagreed with the human eye, we trust the eye.

## Results

### 1. The bigger model does better on scores, but not automatically to the eye

| 10 sentences, average | MuseTalk (English / Spanish) | LatentSync 1.5 (English / Spanish) |
|---|---|---|
| Sync confidence, higher is better | 5.75 / 4.58 | 7.32 / 6.60 |
| Gap left open on B, P, M, lower is better | 0.75 / 0.79 | 0.39 / 0.45 |

Most real speakers we measured left a gap of about 0.14 to 0.45. LatentSync's sync score is favoured by the way it was trained, so it flatters that model. To the human rater, LatentSync's teeth looked strange, something no score caught.

### 2. The missing lip closing comes from the model, not the voice

We fed real human speech into MuseTalk instead of a computer voice. The lips still closed far less than the real speaker's did. Changing the voice moved the sync score, but not the closing.

### 3. A cheaper setup kept the same scores

With LatentSync 1.5:

- 5 refinement passes instead of 20 gave the same sync and lip-closing scores.
- Storing the model at lower precision (8-bit) did too.
- Peak graphics memory fell from about 6.7 GB to about 2.2 GB.

This has not been compared by eye against the expensive setup, and the scores do not measure teeth.

### 4. Part of the blur was in the surrounding code

The standard code pasted the whole redrawn face back and saved the video with a weak compression setting. Pasting back only the lower face and saving properly raised eye-area sharpness from 47% to 87% of the real footage. The mouth itself is still soft, at roughly 20% to 25% of real detail.

### 5. Without a graphics card it is far too slow

On the laptop's processor alone, the main model needs about 13 minutes for a 3-second clip.

## Training the model on one person

We then tried to teach MuseTalk one specific speaker from about 13 minutes of freely licensed video, keeping some speech aside to test on.

**The first attempt looked like a success and was not.** On the standard test, how well the mouth followed the real one jumped from 0.63 to 0.82 in English (1.0 is perfect). But the trained model still followed the mouth when we gave it the **wrong audio**.

The reason: the face crop the model receives stops at the chin. An open mouth makes a taller crop, so the model could read the answer from the shape of the picture instead of listening. On real dubbing, where new speech goes over different footage, it got **worse**:

| Real dubbing (English / Spanish) | Before training | After training |
|---|---|---|
| Follows the new speech | 0.69 / 0.67 | 0.50 / 0.59 |
| Copies the original footage | 0.15 / 0.04 | 0.52 / 0.46 |

This kind of shortcut is already known in the field; [LatentSync's authors describe it](https://arxiv.org/abs/2412.09262). The lesson we take from it: **always test with wrong audio and on real dubbing.**

## Second round

| Experiment | Outcome |
|---|---|
| Different crop sizes and paste methods, no training | No improvement. Tight crops produced a double chin and followed the speech worse |
| A very small model that predicts mouth opening from audio only, never seeing the face | **Promising.** 0.72 / 0.70 against MuseTalk's 0.63 / 0.61 on unheard speech |
| Retraining with a crop that leaves out the chin | Trained. Testing not finished |
| Training with an automatic lip-sync judge in the loop | Not run yet |
| Training on the mouth first, then the whole lower face | Not run yet |

The audio-only result comes with limits: the small model learned from that one speaker and MuseTalk did not, and it predicts only how open the mouth is, not its shape or the teeth. Still, it suggests the audio carries more mouth information than the video model currently uses.

## What we withdrew along the way

- "Spanish closes the lips far less than English": caused by a flawed first measure.
- "Small models barely move the lips": not supported once compared with real speakers.
- "The cheap setup is about 7 times cheaper": the figure mixed in a setting that lowers quality. The supported statement is 4 times fewer refinement passes.
- "The first training run improved the model": it had learned a shortcut.

## Limits

- One test face for the model comparisons and one speaker for training.
- Small test sets: differences between close results may be noise.
- One human rater, not blind.
- No automatic measure yet for bad teeth.
- Research only. No footage of real people saying words they did not say is published.

## Next steps

1. Finish testing the chin-free training.
2. Try training with the lip-sync judge and the mouth-first order.
3. Explore predicting mouth movement from audio first, then drawing it.
4. Run a blind rating with several people.

## Related work

- [LatentSync (ByteDance)](https://arxiv.org/abs/2412.09262)
- [MuseTalk](https://github.com/TMElyralab/MuseTalk)
- [FlashLips](https://arxiv.org/abs/2512.20033), which reports a fast two-stage approach close to our third next step. We have not tested it, and found no downloadable code when we looked.
