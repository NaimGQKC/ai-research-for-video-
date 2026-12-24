# P42. Calm cheeks and a crisper mouth (paste-side fixes, no graphics card)

Started 2026-12-24, about 20:00.

## Why
The owner showed the clip of their own face to friends: lip sync "excellent", one friend noticed nothing, another saw it was AI because shadows around the cheeks suddenly go softer or change place too fast. The owner also finds their own clip softer than the clips of the presenter.

## What the clips say (`harness/eval/shade_check.py`, aligned faces, moving-border runs)
Owner's 45 s in 3 parts against 20 finished held-out clips (6 people). One clip of the owner, so this describes, it does not prove a cause.

| | owner | presenter (3 clips) | other people |
|---|---|---|---|
| detail kept around the mouth, made / real | 0.67-0.70 | 0.48-0.66 | 0.46-0.77 |
| very fine lip detail kept | 0.49-0.55 (2 parts) | 0.40-0.53 | 0.40-0.84 (4 clips) |
| light-dark spread on the cheeks (grey levels) | 32-33 | 17-23 | 15-33 |
| shading movement the model adds to the cheeks, per frame | 2.4-2.9 | 1.2-2.6 | 1.1-2.3 |
| source enlarged to reach the model's picture | 1.12-1.18x | 0.76-0.90x | 0.58-2.84x |

- **Softness: the owner's clip does NOT lose more detail than the presenter's by these measures.** The model loses about half of the very fine lip detail on nearly everyone. Why it looks softer to the owner is a guess: hard sunlight and sharp surroundings next to it, big lips and visible teeth, and full-screen viewing of a face instead of a small panel. Not tested.
- **Shadows: the owner's clip has the most added shading movement** (mean 2.6; the next person is at 2.0), and nearly the strongest light and shade. This fits the friend's remark. Part of that movement is right: a new sentence moves the cheeks differently.

## The two fixes (`harness/product/seam/calm.py`, both known tricks)
1. `calm`: on the outer cheeks above the mouth line, keep the real skin and take from the model only its smooth shading, evened out over about 7 frames (frequency separation from photo retouching, plus temporal smoothing). Mouth, chin and jaw stay as made.
2. `crisp`: raise two detail bands of the made mouth to 90 % of the sharpness of the person's own footage, gain between 1 and 2, changing slowly. Adds no new content. In round 3 a mild sharpening of MuseTalk's mouth gave no clear difference to the owner's eye.

First 14.5 s of the owner's clip: added shading movement on the cheeks 0.97 to 0.39, worst 1 % of frames 2.96 to 0.79, cheek detail 0.93 to 1.00 of real. **These numbers fall by construction** (the fix removes what is measured), so they show it works as written, not that it looks better.

## Rules (written before any answer)
1. Owner's clip, blind, three versions A/B/C in random order (old paste, `calm`, `calm` + `crisp`). One clip, so it only decides what to try next.
2. If either fix is preferred there, blind pairs on held-out clips: the 28 P41 windows, new paste against old paste on the same `shift` runs, at least 10 decided pairs, at least 4 people. The owner says which looks more real and names halos, painted lips or marks on the cheeks. A claim needs a two-sided sign test p < 0.05.
3. Numbers may only stop a fix, not pass it: stop if the lip opening changes by more than 0.01, or LSE-C falls by more than 0.3, on average.
4. Known risk: a deep cheek fold of the original words may stay visible while the new mouth is shut.

## Speed note
Between 15:35 and 20:03 the laptop was in standby (Windows events 506 and 507). The run went on, but the processor ran at about 10 % speed and each clip took about 17 minutes instead of 6.5. **Timings of P41 clips made in that window must not be used.**

Looked at 12 stills of 4 other people (presenter, omar, raphael, valentine; beards and deep cheek folds): no ghosts or halos seen, skin detail back on the cheeks. When the head moves fast (presenter_1) the made mouth stays smeared; sharpening does not repair that.
