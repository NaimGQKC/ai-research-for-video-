# I1: Commercial licence audit of the dubbing inference path (2026-12-22)

**Not legal advice.** A researcher's reading of licence files and terms, for Spain/EU. Get a lawyer before charging a client.
Tags: [read page] = fetched (through a summarising fetch tool, so re-read the original before relying on a quote); [local file] = read on this laptop; [snippet] = search-result text only; [inference] = my reasoning. Nothing was downloaded, installed or run.

## 0. Bottom line

- As coded today the pipeline is **not commercially clean**. Three loaded weight files rest on data whose terms say non-commercial: **face parsing (CelebAMask-HQ)**, **S3FD (WIDER FACE)**, **DWPose (COCO-WholeBody + UBody)**.
- All three can be removed or replaced. Face parsing is not even used by the tight paste, yet is still loaded.
- What remains is the **MuseTalk weights**: the authors allow commercial use but point to the HDTF owner, and part of the training data is private. No drop-in clean replacement was identified.
- Whether a dataset's "non-commercial" term carries over to trained weights is **unsettled** [snippet, inference]. The ratings below take the cautious view.

## 1. What is actually loaded

From `harness/product/tight_batch.py` and `tight_fast.py` [local file]:

- `load_all_model`: MuseTalk `unet.pth` and `musetalk.json`, the SD VAE in `models/sd-vae`, a positional encoding.
- `models/whisper` (whisper-tiny).
- `import musetalk.utils.preprocessing`: **on import** it builds DWPose (`dw-ll_ucoco_384.pth`, through mmpose) and `FaceAlignment` (S3FD). `s3fd.pth` is not next to the code, so it is fetched from adrianbulat.com; a cached `s3fd-619a316812.pth` is in the torch hub folder.
- `FaceParsing(...)`: BiSeNet `79999_iter.pth` plus `resnet18-5c106cde.pth`, built **unconditionally** (tight_batch line 24, tight_fast line 30) although only the `official` paste arm uses it.
- ffmpeg (conda-forge 9.1.0 **gpl** build, with libx264), OpenCV 4.9.0.80, librosa.
- `latentsync_syncnet.pt` is on disk but not loaded at inference.
- S3FD is nearly redundant: the face box comes from the landmarks; S3FD is only a "no face" gate and a fallback for a bad box.

## 2. Component table

Risk: **High** = the terms say non-commercial; **Med** = allowed with an open question; **Low** = permissive.

| Component | Licence | Commercial use? | Risk |
|---|---|---|---|
| MuseTalk code | MIT | Yes | Low |
| MuseTalk 1.5 UNet weights | MIT tag; "any purpose" | Authors say yes, with HDTF caveat | **Med** |
| Its training data: HDTF + private set | HDTF: CC BY 4.0; private: unknown | Unclear | **Med** |
| SD VAE ft-mse | MIT tag | Yes | Low |
| Whisper tiny | MIT (GitHub), Apache-2.0 (HF) | Yes | Low |
| DWPose weights | Apache-2.0 tag; data is non-commercial | Doubtful | **High** |
| S3FD weights | none stated; WIDER FACE CC BY-NC-ND | Doubtful | **High** |
| BiSeNet face-parsing weights | code MIT; CelebAMask-HQ non-commercial | Doubtful | **High** |
| ResNet18 ImageNet weights | torchvision; ImageNet terms non-commercial | Unclear | Med |
| mmpose, mmcv, mmdet, mmengine | Apache-2.0 | Yes | Low |
| face_alignment code (vendored) | BSD-3 | Yes (code only) | Low |
| PyTorch / diffusers, transformers | BSD-3 / Apache-2.0 | Yes | Low |
| librosa / soundfile / soxr | ISC / BSD-3 / LGPL-2.1+ | Yes | Low |
| chumpy (mmpose dependency) | MIT | Yes | Low |
| OpenCV (wheel bundles FFmpeg) | Apache-2.0; FFmpeg LGPL-2.1 | Yes | Low |
| ffmpeg gpl build + x264 | GPL-2.0-or-later | Use yes; duties if you ship it | Low (own use) / Med (distributing) |
| SyncNet `syncnet_v2.model` (evaluation only) | code MIT; model "for research purposes" | Keep out of the product | Med |

## 3. The sentences that matter

**MuseTalk.** README [local file; HF card read page]: "The trained model are available for any purpose, even commercially." and, separately, "Please, communicate with the HDTF owner about commercialization issues." `NOTICE` repeats the second and names the data as "HDTF and private dataset" [local file]. README also: other models used "must comply with their license".

**HDTF.** "available to download under a Creative Commons Attribution 4.0 International License" [read page, github.com/MRzzm/HDTF]. CC BY permits commercial use with attribution. The page says the data is YouTube URLs and does not address rights in the underlying footage or the consent of the people shown [read page]. The private set cannot be checked. MuseTalk borrows the *architecture* of the SD 1.4 UNet [local file]; the repo's stage-1 config has `random_init_unet: True`, so inheriting SD's OpenRAIL-M terms looks unlikely [inference; not proven for the released file].

**SD VAE.** Card tag "License: mit"; fine-tuned on LAION subsets [read page].

**Whisper.** "code and model weights are released under the MIT License" [read page, github.com/openai/whisper].

**DWPose.** The HF card tag is apache-2.0 with an empty README [read page]; `NOTICE` lists Apache-2.0 [local file]. The local config trains on `CocoWholeBodyDataset` plus 15 UBody scenes [local file].
- COCO-WholeBody: "COCO-WholeBody dataset is ONLY for research and non-commercial use." Commercial use of the annotations: contact the owners [read page, github.com/jin-s13/COCO-WholeBody].
- UBody: access form says "This data is made available only for noncommercial research purposes." [read page]
- The backbone's pretrain file name is `aic-coco` [local file]; AI Challenger terms **not found**.
- The model publisher's Apache tag cannot grant rights the data owners withheld [inference].

**S3FD.** face-alignment is BSD-3 but states nothing about the weights [read page]. `NOTICE` links yxlijun/S3FD.pytorch with no licence [local file]; that repo shows none and trains on WIDER FACE [read page]. That these particular weights were trained on WIDER FACE is [inference]. WIDER FACE is tagged cc-by-nc-nd-4.0 on HF [read page]; its official site did not load.

**Face parsing.** CelebAMask-HQ: "available for non-commercial research purposes only", with a bar on commercial exploitation of "any portion of derived data" [read page, github.com/switchablenorms/CelebAMask-HQ]. It does not say whether trained weights are derived data. The HF mirror the script downloads from is tagged "wtfpl" [read page]; a re-uploader cannot relax the dataset owner's terms [inference].

**ResNet18.** torchvision: pre-trained models "may have their own licenses or terms" derived from the training data [read page]. ImageNet: "only for non-commercial research and educational purposes" [read page, HF imagenet-1k card].

**ffmpeg / x264.** conda metadata: GPL-2.0-or-later [local file]. Running a GPL program does not normally put its licence on the videos it outputs [read page, GNU GPL FAQ]. If you hand the tool to clients with ffmpeg bundled, GPL duties apply; use an LGPL build with a hardware encoder, or have them install ffmpeg themselves [inference]. H.264 patents are separate from copyright: Via LA's page lists $0.00 for titles of 12 minutes or less under title-by-title terms [read page]; whether that covers this use is not established.

**SyncNet.** "The model can be used for research purposes under Creative Commons Attribution License." [read page, robots.ox.ac.uk/~vgg/software/lipsync]. It uses its own S3FD weights. Keep it for research; do not build paid "quality scoring" on it [inference].

## 4. What blocks, and the clean replacement

| Blocker | Action | Replacement |
|---|---|---|
| BiSeNet + ResNet18 | **Delete** | None needed: delete the `FaceParsing` import/line and the `official` arm in the product script. If segmentation is ever needed: MediaPipe image segmenter (check its model card; not checked). |
| S3FD | **Delete** | None needed once landmarks supply box and presence. |
| DWPose (+ mmpose, mmcv, mmdet) | **Replace** | MediaPipe Face Landmarker (478 points, detector included). |

**MediaPipe licence.** A third-party HF repackaging tags it apache-2.0, "Stated as Apache License, Version 2.0 in the bundled upstream Google model-card PDFs" [read page, litert-community/MediaPipe-FaceLandmarker]. Open the Google PDFs yourself before shipping. The training data is not published on that page.

**The tight paste and the jaw warp need only landmarks** [local file]:

- Tight paste: mouth points 48-67, on the source frame and on the generated 256 px crop.
- Jaw warp: jaw 0-16, nose 27-35, eyes 36-47, mouth 55-59.
- Crop box: min/max x, max y of the 68 points, and point 29 (nose).

So nothing else is required from DWPose, S3FD or face parsing. Catches:

1. A 68-to-478 index map is needed. MediaPipe contours are not the same points, so the crop box will shift. MuseTalk was trained on the current crop rule, so quality may change [inference].
2. MediaPipe must also find the mouth on the generated crop; a tight crop may need padding [inference].
3. `musetalk.utils.preprocessing` must not be imported at all (importing it loads DWPose and S3FD).
4. Existing landmark caches must be rebuilt.
5. Pre-register a check: box difference on existing clips, then same-clip A/B by the owner's eye and SyncNet (research use).

MediaPipe is already used in the eval scripts and in the LatentSync env (0.10.18 on Windows) [local file].

**Traps.** YuNet is MIT [read page] but gives no dense landmarks and its training data was not named on the page. **LatentSync is not a clean escape**: the local copy uses InsightFace [local file], whose pretrained models "are available for non-commercial research purposes only" [read page, github.com/deepinsight/insightface].

**The MuseTalk weights (remaining Med).** Options: (a) write to TME and the HDTF authors and keep the answers; (b) accept the documented risk on the strength of the authors' statement and HDTF's CC BY tag; (c) pay for a hosted service with commercial terms, which breaks the local, EUR 0 goal. Retraining on licensed data is not realistic on 8 GB (see `../03-landscape-and-lip-quality.md`).

## 5. Voice / TTS (see F2)

Candidates: **Qwen3-TTS Base** (Apache-2.0 tag [read page]) and **Chatterbox Multilingual V3** with the es-es pack (MIT [from F2]; project retired). Kokoro is Apache-2.0 but cannot clone. Avoid for paid work: XTTS-v2, F5-TTS weights, Voxtral TTS, Fish S2 Pro (non-commercial or separate licence; see F2 for confidence levels). **edge-tts**, used for test audio, calls Microsoft's hosted Edge voices: I found no official grant of commercial rights [snippet], so treat it as research-only and do not ship it (it is not local either). Their training data was not audited here.

## 6. EU AI Act and consent (6 lines; see E1)

1. Art 50(4): deployers must disclose that a deepfake (resembles existing persons, would seem authentic) "has been artificially generated or manipulated" [read page, artificialintelligenceact.eu]; applies since 2 Aug 2026.
2. Art 50(2): providers must mark output machine-readably [read page]; the Omnibus (Reg. (EU) 2026/1744) extends only to 2 Dec 2026, for systems already on the market before 2 Aug 2026 [snippet]; assume a new tool must mark from day one.
3. Art 50(5): clear notice at latest at first exposure [read page]. Put a visible "AI" mark plus signed metadata/watermark; the current product scripts add neither [local file].
4. Written consent from each person whose face or voice is used: purpose, platforms, duration, revocation; GDPR applies to the recordings and landmark caches [inference]. The CC licence on test footage is not consent for new speech [inference].
5. Spain: Proyecto de Ley Orgánica 121/000103 (honour, privacy, image; BOCG 27 Jul 2026) would make unauthorised AI use of a voice or image for advertising unlawful; a bill at last information [snippet].
6. Physiotherapy: never use patients' faces, voices or health details without a separate, specific legal basis [inference].

## 7. Ranked action list

1. **Now:** treat the current pipeline as research-only. No paid or client-facing clips from it.
2. Remove `FaceParsing` from the product scripts (small edit; removes CelebAMask-HQ and ImageNet weights).
3. Write a `landmarks.py` on MediaPipe that replaces DWPose and S3FD; rebuild caches; run the A/B check in section 4.
4. Make a clean product environment without mmpose/mmcv/mmdet, the face-parsing and DWPose folders, the S3FD cache, SyncNet and `latentsync_syncnet.pt`. Keep the research environment separate.
5. Email TME (MuseTalk) and the HDTF authors asking for written confirmation of commercial use of the v1.5 weights. The owner sends these; nothing was sent.
6. Drop edge-tts from anything client-facing; choose Qwen3-TTS or Chatterbox after the F2 listening test.
7. Add the "AI" mark, metadata, consent form and generation log.
8. Keep a `THIRD_PARTY_NOTICES` file (MIT, BSD, Apache notices; HDTF attribution) if anything is distributed.
9. Before the first invoice, one hour with a Spanish IP/data-protection lawyer on: MuseTalk weights, dataset terms versus weights, consent wording.

## What I could not verify

- Whether non-commercial dataset terms legally bind trained weights in the EU/Spain: no ruling found.
- The private MuseTalk training set: nothing known. Consent or copyright status of HDTF's YouTube footage.
- Exact training data of the cached S3FD file and of the `79999_iter.pth` file (the latter inferred from the upstream face-parsing project and `NOTICE`; its own training page was not read).
- Official WIDER FACE and ImageNet pages (timeouts; HF copies used). The full UBody data licence. AI Challenger terms.
- MediaPipe's Google model-card PDFs and training-data provenance; MediaPipe quality as a MuseTalk landmark source (untested).
- H.264 patent position for this use. NVIDIA CUDA/driver terms, and minor Python dependencies (gradio, tensorflow, moviepy/imageio-ffmpeg and others are installed; not audited because the two product scripts do not import them directly).
- Licences of TTS training data; whether the omnibus and Spanish bill texts have changed since the sources seen (official journal text not read).
