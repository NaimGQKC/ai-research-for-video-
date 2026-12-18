# Novelty check (2026-12-18, quick web search only; nothing below was opened in full, all claims are [unverified: from search summaries])

Question: has anyone already done what we found? Short answer: **parts of it are known; do not claim "first" without a proper literature check.** What looks like ours is the combination, the measurements on a laptop and the negative results.

## Tight mouth-only paste-back (our P8 win)
- Known as a design pattern. LiveSync (arXiv 2610.23558) pastes only the generated region back and copies every pixel outside the edit mask from the source frame. https://arxiv.org/html/2610.23558
- SyncAnyone (arXiv 2512.21736) discusses the mask-size trade-off (too tight limits lip expressiveness, too wide corrupts identity and background) and uses a union of generated and ground-truth masks onto the untouched background. https://arxiv.org/pdf/2512.21736 (our union mask is the same idea).
- JOLT3D (arXiv 2507.20452) reports that a large mask in LatentSync causes flicker near the mouth and that MuseTalk cannot change the chin contour. https://arxiv.org/pdf/2507.20452 (a known limit of a tight mask: the chin stays as in the source video; we have not measured it).
- MuseTalk's own default paste-back is a face-parsing jaw mask over the lower half of the face (our reading of `musetalk/utils/blending.py`, verified in the local code). What we measured: replacing that with a tight mouth-only mask is clearly preferred by one rater on a hard face. A defensible claim: "on MuseTalk 1.5, restricting the paste to the mouth removes most of the visible diffusion; cheap, no training". Not a new method.

## Real mouth pieces from the person's own footage (our P5-P7)
- Old idea: Video Rewrite (Bregler, Covell, Slaney, SIGGRAPH 1997) reorders mouth images from existing footage by triphone to match new audio; later work (Ezzat et al., 2002) learned prototype mouth shapes. https://www.mit.edu/~9.520/spring09/Papers/VideoRewrite.pdf
- Memory-based neural lip sync stores learned lip features, not pixels (SyncTalkFace, AAAI 2022). https://arxiv.org/pdf/2211.00924
- A 2026 paper reuses previously generated lip-sync clips when viseme sequences match (viseme caching). https://link.springer.com/article/10.1007/s44230-026-00170-5
- Not found in these searches: a modern neural-inpainting + real-mouth-patch retrieval hybrid chosen sequence-aware (Viterbi with switch cost) for crispness on consumer hardware. Absence of results is weak evidence; our own result with it was also negative or mixed.

## Speed
- MuseTalk claims 30+ fps at 256 px on a V100 (project claim); third-party figures exist for newer GPUs; no 1.5 per-second-of-video figure on an RTX 2080-class card found. https://arxiv.org/html/2410.10122v3 ; https://huggingface.co/TMElyralab/MuseTalk . We measure ours (product timing run, see report).

## What we can honestly say we add
1. A reproducible measurement set on one consumer laptop (timings, memory) for MuseTalk 1.5 and LatentSync 1.5/1.6.
2. Negative and corrected results with controls (wrong-audio, dubbing, flicker vs real) that show common metrics (sync score, sharpness, mouth-follows) can mislead.
3. A blind-by-eye comparison on a hard face (older, wrinkled) where tight-mask paste-back clearly wins.
Before any paper claims novelty: run a proper search (Google Scholar, arXiv, Semantic Scholar) for "mouth-only paste-back", "mask size lip-sync", and "retrieval lip sync".
