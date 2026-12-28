# Another outfit from the same clip (28 December 2026)

**The owner:** "is there a way to quickly change the look for the video? You don't want to have a person film the same video with the same fit every single time, or maybe you want it, for them to remember you."

**Built:** `harness/product/look.py`. Google's free clothes finder (MediaPipe selfie multiclass, 16 MB, processor only) marks the clothes, brightness tells jacket from top, then colour and base brightness are replaced while folds, light and texture stay. It runs on the finished face clip, so the lips are not drawn again and need no new test.

**First check, the owner's clip, 5 s, navy jacket and white top:** mean colour of the jacket jumps from frame to frame by 0.6 (lightness), 0.1 and 0.2 against 0.4, 0.1 and 0.1 as filmed; about 0.2 % of the pixels blink for one frame; no colour on face, neck or sky in the stills looked at. 0.47 s per frame on the processor while the graphics card was busy, so about 5 minutes for 13 s of face. Then made faster (four finders side by side, only the area with clothes): 0.25 s per frame, the same file to the last pixel.

**Limits:** colours only, not another cut of clothes; one person, one jacket tested; strong patterns, clothes of the same brightness and long hair over the shoulders not tested. Making dark clothes light also lifts noise (camel). A real change of clothes or room needs a picture model per frame: heavy, and flickers. The app must recolour only a person's own clip.

**Same look or a new one each time?** Not measured by us. A guess to be tested with real posts: keep one colour per person or series as a signature, and change it between series.

# P75, written before the first picture: other clothes, not only another colour
**The owner:** "what about changing the fit, like not just the color of the jacket?" Colour cannot do that; the clothes must be painted new in every frame. **Way tried:** Wan 2.1 VACE 1.3B (Apache 2.0, 7 GB file, made for repainting a masked part of a video from a sentence) repaints only the clothes; the finder of `look.py` gives the mask. Done **once per person and outfit** on their one clip, stored, and used by every later video, so it adds nothing to the cost per video. The lips are drawn afterwards as always.
**First look:** 33 frames of the owner, a navy blazer with a white shirt, 480 x 848, 20 steps.
**Goes on if:** it runs in 8 GB; the clothes look real and are the ones asked for; they keep their shape over the clip (no swimming buttons or lapels); neck and jaw edges are clean. My eye first, then the owner's.
**Expected trouble:** softer than the filmed face (480 against 720 wide); the whole 45 s must be made in pieces of about 3 s that have to match; the light must fit.
**Other candidate:** FASHN VTON 1.5 (Apache 2.0, 1.9 GB), single pictures from a photo of a garment; no video.

**P75, first look: works.** 33 frames, navy blazer and white shirt, 20 steps: 1,186 s (the card paused for heat and shared its last minutes with a voice job), most graphics memory 6.0 GB. By eye, five moments: a real-looking shirt and lapels, the same in all of them, clean neck and jaw, face and background untouched. Faults: blazer dark and a little too blue, a pink spot at the left edge in one frame. Still open: flicker in motion, joining several pieces, and time: at this speed 15 s of face would take about 3 to 4 hours, once per person and outfit. Next: fewer steps, then two pieces that must join.

**The owner's verdict on the blazer picture (28 December): "looks horrible". P75 is closed;** my own eye had called it good, so my eye is not a judge of this. No outfit changes in the product. The model files (19 GB, `ai-video-work/fit`) can go when space is needed.
