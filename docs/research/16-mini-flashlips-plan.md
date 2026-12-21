# 16 - "Learn from FlashLips up to a point" (plan, 2026-12-21, not started)

Source facts (read from the paper by a sub-agent, arXiv 2512.20033v2; see 15-literature-review.md): one-step latent editor in the SDXL VAE space, 250 M parameters (U-Net), inputs = masked source latent + reference latent(s) + a 12-number "lips vector" (8 from a frozen expression encoder + 4 from a mouth-crop CNN); output = a residual added to the masked latent. Reconstruction losses only: latent L1 (0.1), pixel L1 on the mouth (10), mouth-only L1 (100), VGG (50), face-identity VGGFace (5). A second stage ("LipsChange") makes it mask-free. A separate 150 M transformer predicts the lips vector from wav2vec audio (flow matching). 11 M iterations on 8x H100, ~500 h of video. Code not released. Its inconsistencies: lips vector size (12 vs 88+44), ResNet-34 vs 50, unclear input channels (52), unstated mouth-loss threshold.

## What we already have that is the same shape
MuseTalk 1.5 is also a one-step latent editor with a masked frame + a reference frame as input (SD VAE, Whisper audio). So the skeleton is not new to us. The differences worth testing:
1. **Control signal.** FlashLips drives the editor with a small explicit "lips vector"; MuseTalk is driven by Whisper features directly. An explicit low-number mouth state would let us check and force closure (our silent-audio test shows MuseTalk rarely closes the mouth even for silence).
2. **Several reference frames** (paper: 1 -> 4 references moves cross-audio FVD 41.4 -> 29.4; ablation, one dataset). MuseTalk uses one reference.
3. **Loss weights**: mouth-focused pixel losses (x10, x100) instead of full-face losses.
4. **Evaluation set**: FID, FVD, HyperIQA, VBench, LipScore, identity cosine.

## Tests, cheapest first (each needs a pre-registered rule before running, per RESEARCH_RULES.md)
- **T1 (no training): more references at inference.** Feed MuseTalk 4 chosen references instead of 1 (e.g. average or best-of by mouth appearance). Metric: crop-level sharpness of mouth + owner blind pick + SyncNet. Cheap, uses our P7-style tooling. Pass rule to be written first.
- **T2 (small training): lips-vector predictor.** Train a small audio -> mouth-landmark-vector model (we already extract DWPose mouth landmarks, 20 points) on our own footage. Check: does it predict closure (B/P/M) better than the generator's own implicit behaviour? Our earlier audio -> opening regression with little data was weak, so expect to need more data (public talking-head sets need disk and licence checks).
- **T3 (scaling study, the only part that could be new): a mini FlashLips.** Train a 10-30 M parameter reconstruction-only editor at 128-256 px on a few hours of video (our own licensed clips only), and plot quality against iterations and data size. The paper gives NO curve for either, so a small-scale curve on one 8 GB card is information it lacks. Honest limit: we cannot reproduce its quality; we can only show how fast quality grows with compute and data at small scale.
- **T4: adopt their metrics** (HyperIQA, FID/FVD, LipScore) next to ours so numbers are comparable.

## Not planned
Reproducing the 11 M-iteration training; distilling the encoder; the LipsChange stage (needs a converged editor first).

## Constraints / asks
- Disk: about 38 GB free on C: minus model weights; any new dataset download (e.g. HDTF) needs the owner's OK and a licence check first.
- One GPU job at a time; log GPU clock/temperature with timings.
- Check monthly whether FlashLips code appears; if it does, T3 changes to "run theirs".
