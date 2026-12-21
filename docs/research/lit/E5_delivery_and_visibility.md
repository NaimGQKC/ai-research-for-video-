# E5 - Delivery chain and visibility of artefacts (2026-12-21)

Tags: [read page] = fetched and read; [abstract only] = abstract or search snippet only; [inference] = my reasoning/arithmetic; "not found" = searched, no source. Platform specs are UPLOAD specs; actual transcode ladders are mostly unpublished.

## 1. Platform specs (upload side) and what is known about re-encoding

| Platform | Upload spec | Delivered side |
|---|---|---|
| Instagram Reels | 1080x1920 recommended, min 540x960, H.264 or HEVC, closed GOP, 4:2:0, 23-60 fps, VBR max 25 Mbps, AAC 48 kHz, 3 s-15 min [read page: ayrshare.com/docs/media-guidelines/instagram; third-party API doc, not Meta]. Help page itself did not render [read page: empty]. Search snippet only: "Upload at highest quality" toggle exists. | Meta makes several encodings per upload; "basic ABR" is the most watched; bitrate ladder, CRF not published [read page: engineering.fb.com 2022 Instagram post]. For a 1080p upload Meta may create "seven resolutions and five CRFs, 35 encodings" and uses AV1 on iPhone (65% lower bitrate than AVC in one example) [read page: engineering.fb.com 2023 AV1 post]. A single third-party ffprobe anecdote: 720x1280 H.264 at 1.35 Mbps [abstract only, weak]. |
| Facebook Reels | 1080x1920 recommended, min 540x960, 24-60 fps, H.264/H.265 (VP9, AV1 ok), 4:2:0, closed GOP 2-5 s, fixed fps, AAC-LC 48 kHz 128 kbps+ [read page: developers.facebook.com Reels API]. No video bitrate stated. | "capped at 720p after upload" (Meta creators page) [abstract only]. |
| TikTok | Ads: 9:16 >=540x960, mp4/mov etc, <=500 MB, min bitrate 516 kbps; codec/fps not stated [read page: ads.tiktok.com]. | Re-encoding uses FFmpeg libraries, metadata traces [abstract only: CEUR Vol-4329 paper2; PDF unreadable here]. Delivered bitrate/resolution: not found. Creator claims of ~720p caps are anecdotal. |
| YouTube / Shorts | Long-form: H.264 High, closed GOP = half fps, 2 B-frames, 4:2:0, BT.709; 1080p SDR 8 Mbps (30 fps) / 12 Mbps (60), 720p 5 / 7.5 Mbps; AAC-LC 48 kHz [read page: support.google.com/youtube/answer/1722171]. Shorts: max 1080p, up to 3 min [read page]. | Re-encoded anyway; ladder not on page. Loudness: widely cited -14 LUFS target, no official page found [abstract only, secondary]. |
| WhatsApp | HD Media toggle: Standard vs HD; HD not available for Status [abstract only: faq.whatsapp.com 759301289012856, page text truncated]. Standard = 480p, per vendor blogs [abstract only, secondary]. Official bitrate/limits: not found. | Source-attribution papers confirm WhatsApp and YouTube re-compress [abstract only]. |
| LinkedIn | Organic: 256x144 to 4096x2304, 10-60 fps, 192 kbps-30 Mbps, <=5 GB, 3 s-15 min [read page: linkedin.com/help/linkedin/answer/a548372]. Ads: H.264, 30 fps [abstract only]. | Not found. |
| Portals | Rightmove ad guide: 1920x1080, 30 fps, MP4/H.264 recommended [abstract only]. Idealista help: photos only; allows YouTube/Vimeo links [abstract only]. Zillow: not found. | Link-out to YouTube/Vimeo means YouTube's chain applies. |

Audio loudness normalisation on Reels/TikTok: not found.

What recompression does [inference + sources]: 1080p masters get downscaled and re-encoded at roughly 0.05 bits/pixel/frame (1.35 Mbps at 720x1280x30 = 0.049 bpp; YouTube's own 8 Mbps at 1080p30 = 0.129 bpp; both my arithmetic). At that budget fine texture is removed first, edges smooth, and static areas are stable. A 2026 preprint finds temporal consistency "degrades non-linearly" with compression, with flicker and unstable textures [abstract only: arXiv 2605.18378]. NIST describes mosquito noise as time-varying aliasing of fine detail along crisp edges, with GOP structure setting its periodicity [abstract only]. LIVE-lab: motion lowers flicker visibility [abstract only]. Nothing found specific to mouth or face regions.

## 2. Phone viewing geometry (my arithmetic, assumptions stated)

- Viewing distance: mean 36.8 cm habitual smartphone use (233 people, Boccardo 2021); 32.2 cm web, 36.2 cm texting (Bababekova 2011); 29.2 cm after an hour of reading [abstract only, PubMed/PMC snippets]. Use 35 cm. No video-specific measurement found.
- Assume a 6.1-inch 19.5:9 phone: ~6.5 cm wide [inference]. Video fills the width: 6.5 cm subtends 2*atan(3.25/35) = 10.6 degrees.
- Pixels per degree (ppd) of the delivered video across the width: 1080 px = 102 ppd; 720 px = 68; 540 px = 51; 480 px = 45.
- Eye limit: measured foveal resolution limit 94 ppd achromatic, 89 red-green, 53 yellow-violet; 21-22 ppd at 20 degrees eccentricity; distance effect "small and inconsistent" [read page: arXiv 2410.06068, Ashraf et al.]. These are high-contrast gratings; low-contrast skin/teeth detail is lower [inference]. Chroma is resolved far worse than luma, which is why 4:2:0 is mostly invisible [abstract only, secondary].
- Face = 1/3 of the frame. Two readings: face width 360 px (1/3 width) or face height 640 px (1/3 height, width ~480). Mouth width ~0.36 of face width [inference, anatomical approximation] = 130-170 px at 1080 wide, i.e. 1.3-1.7 degrees; lip gap when open ~45-80 px = 0.4-0.8 degrees. A 1 px feature at 1080p = 0.6 arcmin, at or below the foveal limit.
- Consequence: at 1080p the screen is just above foveal acuity, but viewers fixate the eyes more than the mouth (not measured here), and delivery is ~720p-class. So the usable mouth detail is roughly 70-100 ppd at best, probably ~50-70 after the platform ladder [inference]. A 256-px MuseTalk crop of a face 240-320 px wide (720p delivery) is upscaled only 0.8-1.1x [inference; depends on the crop margin], so crop blur largely vanishes at 720p but shows at 1080p full-screen (1.4-1.9x).

## 3. What survives compression

- Blur survives and is compression-stable: compression removes high-frequency detail, so an already soft mouth is not made worse and is not hidden either [inference].
- Fine seams/halos: low-contrast, sub-2-px halos are likely hidden by quantisation; high-contrast edges and ringing near the paste border may be amplified into mosquito noise [inference from NIST/LIVE abstracts]. Temporal seam jitter (mask moving by a pixel per frame) is more dangerous than static seams because it forces P-frame residuals [inference].
- Deepfake-detector literature as a proxy for "artefact traces": FF++ c23 = CRF 23, c40 = CRF 40. AUC falls with heavy compression: Face X-Ray 98.52 raw, 87.35 c23, 61.60 c40 [abstract only]; Xception 98.34 -> 70.71, SBIs 91.71 -> 75.43 trained on c23 and tested c40 [read page: ar5iv 2303.17247]. Gaussian noise and 4x downscale hurt detectors as much or more [read page]. Meaning: generator fingerprints are erased by compression, which is the same thing that hides our fine seams [inference]. No study found on human-rated quality of compressed lip-sync output. The talking-head metric study used 256x256 clips shown on a 1080p monitor, and raters were driven by mouth-cavity errors, deformation and blurred faces rather than resolution [read page: ar5iv 2403.06421]. So teeth/mouth-cavity errors, not fine blur, are the likely survivors [inference].

## 4. Implications

- Render/composite at 720x1280 for the generated crop domain, deliver a 1080x1920 master only if the paste/encode cost is small. If the 720 vs 1080 test (Exp 3) shows no preference, ship 720p: it cuts the 83 s paste and encode costs [inference].
- Delivery file: H.264 High, yuv420p, BT.709 tags, closed GOP, `-movflags +faststart`, AAC-LC 48 kHz 128 kbps, constant fps. YouTube explicitly wants no edit lists and moov first [read page]. Export master at CRF 14-16 (visually lossless region is 17-18 per ffmpeg guidance [abstract only]); each +6 CRF is about half the bitrate [abstract only], so CRF 18 is ~1.7x the bitrate of 23 [inference].
- Pre-compensation (all [inference], to be tested in Exp 6): avoid grain, film noise and temporal-noise add-ons; keep any mouth sharpening mild with no halo-prone radius; keep the mask edge static frame to frame (smooth the mask over time); do not add per-frame random dithering; keep identical background pixels between frames so P-frames skip.
- Test after simulated re-encode: yes, always; the owner's current preference was judged on CRF 18 files.

### Simulated platform recompress (proxy, not official)

Anchors: YouTube 8 Mbps 1080p30 [read page]; Instagram 720p 1.35 Mbps [abstract only, anecdote]; TikTok ads min 516 kbps [read page]; WhatsApp Standard 480p [secondary]; Meta uses libx264 in its own benchmark (`-vf scale=-1:720 -c:v libx264`) [read page]. Three tiers, since the true value is unknown:

```
# MILD (YouTube-like)
ffmpeg -i in.mp4 -vf "scale=1080:1920:flags=bicubic,fps=30" -c:v libx264 -profile:v high -preset medium -b:v 8M -maxrate 10M -bufsize 16M -g 15 -bf 2 -pix_fmt yuv420p -c:a aac -b:a 128k out_mild.mp4
# TYPICAL (Reels-like, 720p)
ffmpeg -i in.mp4 -vf "scale=720:1280:flags=bicubic,fps=30" -c:v libx264 -profile:v high -preset medium -b:v 1500k -maxrate 2000k -bufsize 3000k -g 60 -bf 2 -pix_fmt yuv420p -c:a aac -b:a 128k out_typ.mp4
# HARSH (WhatsApp/low-lane-like)
ffmpeg -i in.mp4 -vf "scale=540:960:flags=bicubic,fps=30" -c:v libx264 -preset veryfast -b:v 600k -maxrate 800k -bufsize 1200k -pix_fmt yuv420p -c:a aac -b:a 64k out_harsh.mp4
```
For worst case, run the TYPICAL command twice (upload re-encode then platform re-encode). Always view at phone size, not on a 27-inch monitor.

## 5. Sanity check of our pipeline

- `tight_fast.py` encodes `-crf 18` with default preset, bgr24 -> yuv420p, at the source fps (25), at full frame size; `tight_batch.py` uses CRF 14 at 640 wide for review clips. CRF 18 is fine as a master; the proxy will change the picture more than CRF 14 vs 18 does.
- 25 fps is within IG (23-60) and Meta (24-60) accepted ranges; platforms may convert to 30 fps, which can add judder; keep 25 and compare against a 30 fps resample (Exp 6 control) [inference].
- Missing for delivery: BT.709 colour tags, `+faststart`, explicit `-profile:v high`, closed GOP (`-g 50 -sc_threshold 0`), aac audio at 48 kHz. Nothing here is about quality; it prevents surprise re-processing.
- Review clips are watched on a PC; the real chain is phone + ~720p + ~0.05 bpp.

## Experiments

1. Proxy-chain metrics. Run mild/typical/harsh on the standing P13 clips (tight vs usual paste); compute mouth-ROI SyncNet and closure metrics. Pass: closure/sync change within the run-to-run noise already in the ledger; otherwise report which tier breaks it.
2. Owner's blind 2AFC, tight paste vs usual paste after the TYPICAL proxy, on a phone at ~35 cm. >=30 matched pairs, random left/right, key private (RESEARCH_RULES). Pass: tight preferred in >=21/30 (two-sided binomial p=0.043, my calculation). Run again on HARSH. If neither gives >=21, record "no visible benefit after delivery".
3. 720p vs 1080p render+delivery, ABX on phone after TYPICAL. Pass (ship 720p): correct identification <=20/30.
4. Artefact visibility ladder: synthetic injection of (a) 1-3 px seam halo, (b) mouth crop blurred by 256 -> 192 -> 128 -> 96 px, (c) tooth shimmer, on a real clip, then TYPICAL proxy. 2AFC vs clean, >=30 each. Pass: spend effort only on artefacts detected >=21/30 after proxy.
5. Temporal flicker: mean absolute frame-difference energy in the mouth ROI, generated vs real source, before and after TYPICAL. Pass: generated/real ratio <=1.25 post-proxy (proposed threshold), tight vs usual compared.
6. Pre-compensation: tight paste + {none, mild unsharp, temporal mask smoothing, 25 vs 30 fps} through TYPICAL; blind pick. Pass: a variant beats none in >=21/30, otherwise keep plain.

Gaps: no official transcode ladders for Instagram/TikTok/WhatsApp; no portal video specs (idealista); loudness targets unverified; no study of human-rated compressed lip-sync.
