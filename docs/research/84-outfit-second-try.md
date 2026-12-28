# Other clothes, second and last try (28 December 2026)
**The owner**, who had called the first one "horrible": "did we fully kill the outfit swap. I think it could be nice but whatever." So: one more try, another way, low priority.

**What was different in the first try (P75, doc 80):** the video model made a blazer up from a sentence, at 480 pixels wide. **Now:** a model made only for clothes (FASHN VTON 1.5, Apache 2.0, 2 GB) puts a photographed garment on one still frame. Only if that still looks real would the video model carry it through the clip, with the still as its guide.

# P79, written before the first picture
**Test:** one frame of the owner's clip, 2 to 3 garments from free photos (CC0), 30 steps, one picture each.
**Goes on if the owner, not I, says a still looks real.** My eye was wrong last time. The owner gets one picture, the best one, next to the filmed frame.
**Dropped before that if:** face or neck change where they are not put back; the clothes look pasted; more than 8 GB needed.
**Already known limits:** the model draws 576 x 864, less than the filmed 720 wide; a still says nothing about flicker; carrying it through 15 s of face took 3 to 4 hours at the first try's speed, once per person and outfit.
**Left out:** its people-parser, whose licence was not checked and whose answer is not used in this mode.

## P79, result (28 December 2026): one of three garments looks usable to me, the owner decides
Frame 64 of the owner's clip, 30 steps, one picture per garment, none thrown away. 42 to 57 s each, 2.7 GB of graphics memory (16-bit floats).

| Garment photo (CC0) | By my eye |
|---|---|
| worn leather jacket, white ground | jacket looks real, follows the shoulders |
| dark grey knitted jacket on a hanger | jacket fine, but the hanger was copied as an orange bar at the neck |
| denim jacket on a table | failed: broken collar, a stray arm |

**In all three** the model also redrew the background (building gone, branches smeared). So only the garment is kept, and face, hair and background come from the filmed frame (`harness/eval/p79_back.py`). Where the old collar stuck out, sky and wall are grown in; the bottom of the neck comes from the drawn picture. That took five versions on this one picture, so it is fitted to it and not tested on others.
**Not shown:** anything in motion. One frame, one person. **Lesson for garment photos:** plain ground, no hanger, front view.
**Next, only on the owner's yes:** 33 frames in motion with this still as the guide.
