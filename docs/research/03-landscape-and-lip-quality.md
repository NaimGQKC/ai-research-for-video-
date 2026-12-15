# Landscape + why the lips look bad (2026-12-16)

Tags: **[measured]** by us here, **[paper]** claim from a paper's authors, **[secondary]** blog/aggregator, **[assumption]** my guess.
User verdict after watching the 10 MuseTalk clips: video/identity good, **lips not acceptable**. Audio (free TTS voices) also needs to be better.

## 1. Why MuseTalk 1.5's lips look soft/small (what we know)
- **Known weakness, independent of us.** Several papers say MuseTalk-1.5 and Wav2Lip produce blurred mouths where individual teeth are hard to discern; MuseTalk loses skin texture and has some lip-shape errors; latent-space design loses texture detail [paper: MuseTalk's own paper; HighSync 2605.16918; others]. LatentSync-1.6 renders a "smooth, generic row of teeth" [paper], and LatentSync has "inconsistent closure under silence" [paper]. So no open model is clean here, we are choosing the least bad.
- **Our source clip is a bad fit** [measured: contact sheet of 25 source mouths]. The speaker is very expressive: wide smiles, teeth showing, constant head motion. MuseTalk blends toward a reference frame from the same video, so a wide-smile reference fights against closed-lip sounds. Calm speaker + neutral resting mouth + steady head is the recommended input for this model class [assumption, being tested in section 4].
- **256 px face crop.** MuseTalk redraws a 256x256 face crop, then pastes it back [from the repo]. At high source resolution this is a hard softness ceiling.
- **Spanish is weaker than English** [measured: SyncNet LSE-C 4.6 vs 5.8]. Whisper-tiny audio features and training data are English/Chinese-heavy; a multilingual benchmark paper makes the same point about English-heavy training sets (MTFB, 2510.06612) [paper].
- **bbox_shift does nothing on v1.5** (v1-only parameter). Real v1.5 knobs: `--parsing_mode` (jaw/raw mask blend), `--extra_margin` (jaw room, default 10), `--left_cheek_width/--right_cheek_width` (default 90) [secondary: Replicate wrapper docs, to verify in code].

## 2. Candidate models (all checked for 8 GB / Windows / disk)
| Model | What | Fits 8 GB? | Verdict |
|---|---|---|---|
| MuseTalk 1.5 | mouth inpainting, 256 px | Yes (measured 7.3-7.9 GB, fp16) | Baseline. Soft mouths. |
| LatentSync 1.5 | mouth diffusion, 256 px, SyncNet loss | README: 8 GB min [paper/README] | Next to test. Best published LSE-C. Install blocked by disk (needs ~16 GB). |
| LatentSync 1.6 | same, 512 px, sharper | README: 18 GB. No report of it running in 8 GB found. | Only via CPU-offload experiments. Long shot. |
| Wav2Lip (+HD/GFPGAN) | old, strong sync, blurry | Yes | Non-commercial licence [secondary]. Skip for a product. |
| HighSync (2605.16918) | 512 px latent diffusion, claims plausible teeth | Unknown | Code repo exists (saeed5959/high_sync), weights/completeness unchecked. Authors' claim only. |
| UnAvgLip (2503.06397) | adapter (48M params) on a lip-sync model, targets "lip averaging" (blurred teeth/mustache) | Training 48M params is plausible on small GPU [assumption] | Interesting for the fine-tune idea: per-person identity adapter. Code linked from paper. Not tested. |
| X-Dub (Kling, ICML 2026) | Wan2.2-5B based dubbing, 512 crop | Probably not (5B video model) [assumption] | README not reachable in my fetch; check later. |
| Lip Forcing (2026-07) | few-step real-time, 14B Wan | No (needs Wan2.1-14B). 1.3B weights not released. | Out for now; watch for the 1.3B release. |
| InfiniteTalk (Wan 2.1, fp8) | full avatar/dubbing, "8 GB with low-VRAM flags" [secondary] | Needs 45 GB+ system RAM per earlier note; we have 32 | Out (see plan doc). |
| OmniSync | best reported quality | Not public [paper] | N/A |

## 3. Fine-tuning reality check
- MuseTalk training reports ~54-80 GB per GPU for stage 1 on H20s [secondary: fork commit, to verify]. Not possible on 8 GB; even with tiny batch + gradient accumulation, optimizer + UNet will not fit [assumption]. Would need a rented GPU (not EUR 0).
- Cheaper idea that fits the product: **per-person adapter** (UnAvgLip-style, 48M params) because each real-estate agent is one identity. Needs training data of that agent and probably a rented GPU once. Park until a base model is chosen.
- Cheapest idea first: **fix the input** (source clip, TTS audio), then post-process (restoration), then compare LatentSync 1.5.

## 4. Experiments (this session)
See `docs/research/02-musetalk-results.md` for the baseline. Variant results added below as they finish.

## 5. Post-processing options for soft mouths
- GFPGAN / CodeFormer face restoration is commonly bolted on (e.g. Replicate MuseTalk wrapper offers GFPGAN) [secondary]. A dedicated teeth-restoration paper (HDTR-Net 2309.07495) says generic super-resolution restorers repair frame coherence and tooth texture poorly and can flicker per-frame [paper]. Expect modest gains + flicker risk; test on a few frames first.

## 6. Other ideas not yet tried
- Real human voice (record the agent) or a better local TTS instead of edge-tts voices; confirm sync scores don't depend on the TTS voice.
- Higher-quality input: sharper, well-lit, calm, front-facing source; avoid head motion.
- Per-sentence best-of-N (several seeds/margins, pick best by SyncNet): this is the plan's E2 "redo bad chunks", it needs the base to be good first.
