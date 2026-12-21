# H1: Prior art for the jaw-follow warp

2026-12-21. Read-only literature pass plus a reading of `harness/product/tight_batch.py`. Web search worked (budget not exhausted). Tags: [read page] = I opened the page or PDF (some through a summarising fetch tool), [abstract only], [snippet] = search-result text only, [inference] = my reasoning.

## 0. Verdict

- **The core idea is not new.** Warping the real background face's jaw so it follows the new speech was published in 1997 (Video Rewrite). [read page]
- This corrects `26-p21-jaw-follow-warp.md` ("F1 ... found no prior work") and F1 section 2 ("probably novel"). Both should change before anything is written publicly.
- What may still be ours [inference, search not exhaustive]: a training-free add-on that keeps the source frame's own chin skin and borrows only the jaw motion from a neural lip-sync model (MuseTalk) under a mouth-only paste, with a measured ablation. That is an engineering recombination, not a new method.
- Safe wording: "We revisit background-jaw warping (Bregler et al. 1997) as a training-free fix for mouth-only pasting of MuseTalk output."

## 1. Prior work, harshest first

| Work | What it does with the jaw | Closeness | Kills novelty? |
|---|---|---|---|
| **Video Rewrite**, Bregler, Covell, Slaney 1997 [read page, [PDF](https://www2.eecs.berkeley.edu/Research/Projects/CS/vision/human/bregler-sig97.pdf)] | Sec 4.2.3: output jaw shape mixes the background jaw line and the new-mouth clips' jaw lines. Ears keep the background shape, the chin follows the mouth, weights vary smoothly in between; the background face is warped (Beier-Neely). Sec 5.2.5 checks artefacts on jaw, neck, cheeks: "minor artifacts near the outer edges of the jaw". Difference: its pasted mask includes mouth **and chin**, taken from other clips of the same person | Very high | **Yes, for the warp idea** |
| **Synthesizing Obama** 2017 [snippet; PDF too large to open] | Optical-flow "jaw correction" between the synthesised lower face and the target frame; reports occasional double chin, e.g. chin over shirt | High | Yes, for "fix the jaw mismatch by warping" (which layer is warped: not confirmed) |
| **VDub**, Garrido 2015 [read page, [PDF](https://vcai.mpi-inf.mpg.de/files/EuroGraphics2015/dubbing.pdf)] | 3D blendshapes move jaw, lips, cheeks; re-renders the actor's lower face with albedo from real footage. Also compares a 2D-warp image-based variant (ghosting, stretching) | High in goal, 3D not 2D | Yes, for "new audio, move the jaw, keep the actor's texture" |
| **VideoReTalking** 2022 [read page, [ar5iv](https://ar5iv.labs.arxiv.org/html/2211.14758)] | Expression network predicts dense warp fields of the original frame toward a neutral expression (whole lower half), then a generator re-synthesises the mouth region | Medium: warps real pixels, but to neutralise, and output is later regenerated | Partly |
| **LivePortrait** [read page, [2407.03168](https://arxiv.org/html/2407.03168v2)] | Warping-based portrait animation; lip retargeting module. Paper says lip motion does not affect the rest of the image; no jaw retargeting described | Medium-low | No |
| **IP-LAP** 2023 [abstract only] | Predicts lip and jaw landmarks from audio; warps reference images, then renders | Medium-low: audio-to-jaw exists, but the output is generated | No |
| **DINet** 2023 [abstract only] | Deforms reference feature maps, inpaints | Low | No |
| **Ezzat et al.** 2002 [read page, [PDF](http://www.mit.edu/~9.520/spring09/Papers/siggraph02.pdf)] | Perspective-warps the synthetic mouth (mask) onto background footage; I saw no background-jaw warp | Low-medium | No |
| **Neural Voice Puppetry, Deep Video Portraits** [abstract only] | 3D model plus neural re-rendering | Low | No |
| StyleSync, TalkLip, Diff2Lip | Not opened this pass; as far as I know they generate the lower face [inference] | Low | No |
| Recent masked and mask-free dubbers (StableDub [read page]; UniSync, X-Dub [snippet here, read in F1]) | Change mask or training so the jaw can move | Same problem, other solution | No |
| Flawless TrueSync | No technical detail found [snippet] | Unknown | Unknown |

I found no 2023-2026 paper that warps the source chin after a neural mouth paste (two searches; not proof).

## 2. Speech science

**Jaw and face versus acoustics**
- Mouth-opening area correlates with the audio envelope: average R = 0.45 over 20 GRID talkers (0.31 to 0.65); inter-lip distance in an X-ray set, 0.28. Modulation at 2-7 Hz. These are **mouth** measures, not jaw. [read page, [Chandrasekaran 2009](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1000436)]
- About 65% of the variance in facial motion is statistically tied to speech acoustics, as VDub cites Yehia, Rubin and Vatikiotis-Bateson 1998 [read page of VDub; Yehia itself not opened].

**Does seeing the jaw help?**
- Le Goff, Guiard-Marigny, Benoit 1995, French nonsense words in noise [read page, [PDF](https://www.isca-archive.org/eurospeech_1995/goff95_eurospeech.pdf)]: of the information lost to noise, the natural face restores about two thirds, a synthetic lip model one third, the jaw-plus-lips model and natural lips in between (about half in the results text). At -12 dB, /ʒ/ rose from 12% (lip model) to 48% (jaw and lips), /i/ from 53% to 73%. Caveat: the jaw model is a skull and also shows teeth, so jaw alone is not isolated.
- Speech in noise with the mouth covered still beat audio only (68.6% vs 61.6% keywords, native accent), not for a strong foreign accent. The authors attribute it to jaw rhythm; cheeks and head were also visible. [read page, [Kawase 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10296142/)]
- Areas outside the mouth carry some speech information [snippet: Thomas and Jordan 2004; Preminger 1998].

**Do viewers notice a jaw that does not match?** Not found: no study that manipulates jaw or chin mismatch alone and measures detection or preference. Our blind test is therefore needed, and SyncNet cannot replace it.

[inference] The jaw is a real but secondary cue. The case for the warp should be "the face looks connected", proven by eye, more than intelligibility.

## 3. Warp artefacts and usual fixes

| Artefact | Source | Usual fix |
|---|---|---|
| Jaw-edge, neck, cheek distortion | Video Rewrite 5.2.5 [read page] | Keep the ear end fixed, taper weights (we do, via anchors) |
| Background or collar bending | TPS is a global smooth field [snippet] | Anchor ring; segmentation-limited compositing; content-aware mesh with line preservation [abstract only, [Tang et al.](https://arxiv.org/abs/2205.02538); wide-angle video correction, snippet] |
| Double chin, chin over clothing | Obama [snippet] | Treat clothing as a separate layer that is never moved |
| Jitter | Alignment error [read page, Video Rewrite 4.2.3]; landmark noise (D3/D7: 2410.11828) | Centred landmark smoothing offline; One Euro filter if causal [snippet, [1 euro](https://cristal.univ-lille.fr/~casiez/1euro)]; temporal term in the mesh energy |
| Local stretch or shear | Sparse or uneven control points | More anchors, regularisation; rigid MLS instead of TPS reduces shear [snippet, [Schaefer 2006](https://people.engr.tamu.edu/schaefer/research/mls.pdf)] |

## 4. Issues seen in our `jaw_warp` code (read, not run)

1. **The smoothing lags.** Line 59, `d = 0.5*previous + 0.5*current`, is a causal filter with a mean delay of 1 frame (40 ms). The warped jaw trails the pasted mouth, and our sync offset is already +1 frame. We work offline, so use a centred filter such as [0.25, 0.5, 0.25].
2. **Two landmark contexts.** Generated landmarks come from the bare 256 crop (line 77), source landmarks from the full frame. The nose subtraction removes a global offset, not a per-point chin bias. [inference]
3. **Possible jaw ceiling.** The crop ends 10 px below the source chin (`y2+10`), so the generated jaw cannot drop much further. [inference]
4. **No semantic limit.** The field moves whatever is in the box, including collar, hair and background beside the jaw. `FaceParsing` is already loaded.
5. **Old mouth position still pasted.** `tight()` builds its mask from the unwarped `rlm[48:68]` even after warping, so generated (smooth) skin may cover warped real skin. Minor. [inference]

## 5. Recommendations, ranked

Fix the thresholds before running. At least 30 items per condition (RESEARCH_RULES), paired, 95% bootstrap over sentences. R(x) is the recovery fraction from P19. P21's own pass rule stays as registered; these are follow-ups.

1. **Identity test (cheapest, do first).** Feed the warp a VAE encode-decode of the source crop instead of a generated mouth. The displacement should be zero. Pass: median jaw-point displacement at most 1.5 px in 256-crop units and 95th percentile at most 4 px. Fail: detect generated landmarks on the official-paste composite (same context as the source), or subtract this per-point bias.
2. **Shuffled-jaw control.** Warp with the jaw from a different sentence's generation, keeping the correct mouth patch. Pass for "the gain is speech-synchronous": R(w7) minus R(shuffled) at least 0.3, interval above 0. If shuffled recovers as much, SyncNet is rewarding something else (motion, resampling, softening).
3. **Ground truth with own speech (the one objective test beyond SyncNet).** Take source frames from a different window than the audio; compare the output chin-to-nose distance per frame with the real video of that audio. Pass: median correlation at least 0.5 and at least 0.2 above tight m7 on the same frames. Also report amplitude ratio (ideal 1.0); a low ratio with many frames near the crop bottom supports issue 3.
4. **Centred smoothing** instead of causal. Pass: cross-correlation lag between output chin opening and generated chin opening is 0 frames, LSE-C not worse (lower bound of difference above -0.05), jitter no higher.
5. **Segmentation-limited warp.** Composite warped pixels only inside the union of face and neck before and after warping; never move clothing. Pass: change outside that union at most 1 grey level on average; zero bent-collar or background flags in 30 clips checked by eye; LSE-C within 0.1.
6. **Jitter number.** Frame-to-frame acceleration of chin landmarks in output against the real footage. Pass: at most 1.2x real.
7. **Gain sweep** 0.5 / 1.0 / 1.5 on displacement. Choose by eye, not by LSE-C alone (SyncNet may reward exaggeration) [inference].
8. **Blind eye test**, the deciding one: w7 against m7, randomised side, 30 sentences, sound on. Pass: w7 preferred on at least 20 of 30 items (one-sided binomial p about 0.05; use the majority vote per item if there are several raters). Add the usual paste as a third comparison if rater time allows.

## What I could not verify

- Synthesizing Obama: PDF over the fetch size limit; jaw-correction details and warp direction are snippet-level.
- Yehia 1998, Vatikiotis-Bateson's later work, Summerfield 1979, Preminger 1998 and Thomas and Jordan 2004: originals not opened.
- Chandrasekaran: the last part of the page was not read.
- StyleSync, TalkLip, Diff2Lip, Face2Face, Cosatto and Graf: not opened for jaw handling (one patent page, partly read, showed rigid jaw rotation and bitmap selection).
- Commercial dubbing tools may warp the jaw; no technical description found.
- No study found on viewers detecting jaw-only mismatch, or on Spanish jaw visibility.
- Section 4 comes from reading the code only; nothing was run, and P21 had no result when this was written.
