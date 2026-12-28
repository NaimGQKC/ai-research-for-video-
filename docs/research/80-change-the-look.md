# Another outfit from the same clip (28 December 2026)

**The owner:** "is there a way to quickly change the look for the video? You don't want to have a person film the same video with the same fit every single time, or maybe you want it, for them to remember you."

**Built:** `harness/product/look.py`. Google's free clothes finder (MediaPipe selfie multiclass, 16 MB, processor only) marks the clothes, brightness tells jacket from top, then colour and base brightness are replaced while folds, light and texture stay. It runs on the finished face clip, so the lips are not drawn again and need no new test.

**First check, the owner's clip, 5 s, navy jacket and white top:** mean colour of the jacket jumps from frame to frame by 0.6 (lightness), 0.1 and 0.2 against 0.4, 0.1 and 0.1 as filmed; about 0.2 % of the pixels blink for one frame; no colour on face, neck or sky in the stills looked at. 0.47 s per frame on the processor while the graphics card was busy, so about 5 minutes for 13 s of face. Then made faster (four finders side by side, only the area with clothes): 0.25 s per frame, the same file to the last pixel.

**Limits:** colours only, not another cut of clothes; one person, one jacket tested; strong patterns, clothes of the same brightness and long hair over the shoulders not tested. Making dark clothes light also lifts noise (camel). A real change of clothes or room needs a picture model per frame: heavy, and flickers. The app must recolour only a person's own clip.

**Same look or a new one each time?** Not measured by us. A guess to be tested with real posts: keep one colour per person or series as a signature, and change it between series.
