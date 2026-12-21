# D6: Audio side of lip-sync (features, alignment, +1 frame, TTS) - 2026-12-21

Tags: [read code: file:line] = local MuseTalk/LatentSync/syncnet_python checkout; [read page] = fetched page text; [snippet] = search-result snippet only; [inference] = my reasoning, not verified. "not found" = searched, absent. Nothing run, nothing downloaded.

## 1. How MuseTalk maps audio to frames, and the +1 frame

**Arithmetic** [read code: MuseTalk/musetalk/utils/audio_processor.py:59-92]. Audio 16 kHz -> Whisper-tiny encoder (30 s chunks, all 5 hidden states kept, 384-d) -> 50 tokens/s (20 ms). Frame i (25 fps) starts at token floor(2i). Left pad = 2*2 = 4 zero tokens, window = 10 tokens. In unpadded token index the window is tokens 2i-4 ... 2i+5, i.e. [40i-80, 40i+120) ms, if token k is nominally [20k, 20k+20).
Token centre: HF extractor uses center=True STFT, reflect pad [read page: transformers audio_utils.spectrogram], hop 160, n_fft 400, last frame dropped. Whisper conv1 (k3,p1) + conv2 (k3,s2,p1) [read code: musetalk/whisper/whisper/model.py:134-135] => token j is centred on mel frame 2j = 20j ms [inference]. Window token centres span 40i-80 ... 40i+100, mean 40i+10 ms. So the window is centred ~10 ms (quarter frame) after frame time: slightly future-biased, not a 40 ms shift [inference].
Train and test use the same mapping: training builds cur_t = (start + f*step)*2 with 4 zero tokens left [read code: musetalk/utils/utils.py:187-203], config padding 2/2 [read code: configs/training/stage2.yaml:27-28]. So the net learned whatever offset its data had; a window convention cannot by itself create +1 frame [inference]. LatentSync uses the identical 10-token window (center=2i, left=center-4, right=center+6) [read code: LatentSync/latentsync/whisper/audio2feature.py:36-38], and it was adapted from MuseTalk (header comment line 1).
`delay_frame` is NOT an audio shift: it only changes which reference latent is paired with chunk i (idx=(i+delay_frame)%len(latents)) [read code: musetalk/utils/utils.py:53-58]; inference passes 0 [scripts/inference.py:191]. Useless for timing, except via reference-mouth leakage.
Other checks [read code: scripts/inference.py]: `fps=int(fps)` inside get_whisper_chunk (line 61 of audio_processor) truncates 29.97 to 29, giving drift on non-25 fps inputs; num_frames=floor(len*25) drops a partial last frame. Final mux is `ffmpeg -i audio -i temp_vid out.mp4` with default codecs (inference.py:231-236): audio is re-encoded (AAC) and video was already x264 crf18.

**SyncNet convention** [read code: syncnet_python/SyncNetInstance.py:20-33, 138-143]. calc_pdist compares video feature i with audio features i-15...i+15 (feat2 padded); offset = vshift - argmin. Best audio index = i - offset. So offset +d = frame i matches audio from d frames EARLIER = video late / audio early. Confirmed by a paper: "offset ... 1, meaning that audio starts about 1/25 seconds before the images" [read page: arXiv 2409.00971]. LatentSync's own data fix agrees: for offset d it runs `-itsoffset d/fps` on the audio input, i.e. delays audio [read code: LatentSync/preprocess/sync_av.py:42-43]. => Our +1 = generated lips 40 ms LATE (or audio 40 ms early). SyncNet resolution is 1 frame, output integer.
SyncNet's own bias: MFCC window frame i*4..+20 covers [40i, 40i+200) ms, video 5 frames i..i+4 the same span; frame-centre mismatch about 7.5 ms [inference; syncnet_python:113-124]. Resamples to 25 fps by ffmpeg `-r 25` (run_pipeline.py:267). No paper found reporting a 1-frame bias of SyncNet on re-encoded 25 fps video; one search snippet says LSE values on HDTF changed by ~0.4 between mp4a and mpga audio [snippet, source not verified]. Another snippet: LRW-trained SyncNet deviates on non-English [snippet].

**Data offset (best lead).** MuseTalk's paper: filtered HDTF+VFHQ (~24 h) with SyncNet, removing "low confidence and high offset" clips; threshold not given; multilingual "future work"; Whisper layer and window size not stated [read page: arXiv 2410.10122v3]. Public preprocess.py only converts to 25 fps and segments; no offset correction found [read code: scripts/preprocess.py:310-314]. LatentSync instead SHIFTS each clip to offset 0 using syncnet_python, keeping |offset|<=6 and conf>=3 [read code: preprocess/sync_av.py:61-70; read page 2412.09262]. So MuseTalk can inherit whatever residual offset HDTF/VFHQ have after a loose filter; LatentSync cannot. MuseTalk 1.5's sync loss uses LatentSync-style SyncNet whose mel alignment is zero by construction [read code: dataset.py:230-243], weight 0.05 only. HDTF per-clip offset statistics: not found.

**Cheap tests (no new model):**
- T1 mux control: take a real clip (offset 0), decode frames, re-encode with exactly MuseTalk's two ffmpeg commands (+ its audio file, wav and the TTS mp3 variant), run syncnet_python. If it becomes +1, the cause is the chain, not the model.
- T2 shift test: build whisper_chunks, then `chunks = chunks[1:] + chunks[-1:]` (frame i sees audio of i+1 = 40 ms ahead; same as dropping first 640 samples = exactly 2 tokens) or shift by 1 token (20 ms) for half-frame; mux the ORIGINAL audio. Expect offset +1 -> 0 if cause is model-learned lateness. Also mux-only fix: delay audio 40 ms (`-itsoffset 0.04`).
- T3 calibrate SyncNet: shift a real clip's audio by +-1, +-2 frames and +-20 ms, check offset moves linearly; fit a parabola to the mean-distance curve (dists_npy returned) for a sub-frame estimate; integer rounding of a true 0.6 frame offset looks like "+1".
- Human tolerance numbers (ITU-R BT.1359: audio-early detectable ~45 ms, audio-late ~125 ms) are from memory, not fetched: verify before citing. Our direction (audio early) is the less tolerated one.

## 2. Audio encoders

- Whisper-tiny used by MuseTalk is the MULTILINGUAL checkpoint: local config vocab_size 51865, forced_decoder_ids include language token [read code: models/whisper/config.json:143]. Encoder only, frozen, 4 layers, 384-d.
- Real-time comparison (RAD-NeRF/ER-NeRF, SyncNet conf, higher better): Whisper-tiny 6.97/7.31, Wav2Vec 6.50/6.31, DeepSpeech 6.41/6.71, HuBERT 0.47/0.38 (self-driven mean); Whisper advantage shrinks on synthetic Amazon Polly voices; no per-language test [read page: arXiv 2411.13209].
- PASE (37.7M params, LRS2-trained, GRU+CNN, phoneme-aware): LSE-C 8.71 vs HuBERT 7.66 (NeRF), 8.35 vs 5.07 (3DGS); out-of-distribution audio 8.13 vs HuBERT 6.53; Whisper and wav2vec2 as plain features were worst in its 3DGS table (3.28/3.95). Language, code and licence: not stated [read page: 2504.05803v3]. Caution: renderer-specific, not diffusion.
- LinguaLinker swaps English wav2vec2-960h for XLS-R (436K h, 128 languages) for multilingual; only informal observations [snippet 2407.18595, 2111.09296]. LongCat-Video-Avatar 1.5 moved wav2vec2 -> Whisper-large, qualitative only [snippet 2605.26486]. Audio2Face-3D: v2.3 wav2vec2 layer 4 + autocorrelation, v3.0 HuBERT; claims wav2vec2 "improves multi-lingual capabilities", no multilingual result given [read page 2508.16401].
- Spanish evidence: none direct; MuEx/MTFB and MultiTalk are in `A_closure_language_metrics.md`. Not found: any head-to-head Whisper vs wav2vec2 vs HuBERT vs XLS-R on Spanish lip closure.
- Encoder swap in MuseTalk is not free: UNet cross-attention is 384-d Whisper-tiny; a different encoder means retraining.

## 3. TTS vs human, rate, loudness, silence, noise

Found: only Whisper's reduced edge on Polly voices (above) and Wav2Lip's claim that models work "in any voice, including synthetic" [snippet]. Speaking rate, loudness normalisation, leading silence, sample rate, noise: not found as controlled lip-sync studies. Whisper's log-mel is normalised per clip (extractor does clamp to max-8 dB) so loudness is largely absorbed [inference, not read]. Our own check should be matched-text experiments (see E4/E6).

## 4. Low-dim lip control / checkers

- FlashLips lips vector: 12-D (8 + 4 residual), LEARNED from a frozen expression encoder + MLP + mouth-crop CNN, distilled to a ResNet; Stage 2 predicts it from wav2vec2 features by flow matching; audio checkpoint, layer and frame mapping not stated; no language or offset statements [read page: 2512.20033v1; only first 100k chars read].
- Audio2Face-3D: 169-D coeffs (140 skin PCA, 10 tongue, 15 jaw, 4 eye); v3.0 diffusion ~180M params, HuBERT, 16 kHz, English+Mandarin training; weights under NVIDIA Open Model License, SDK MIT, training framework Apache [read page + snippet]; min VRAM not stated; 3D output, ARKit weights via a separate solve. Has a bilabial closure score (threshold not given).
- Rhubarb Lip Sync: MIT [read page: LICENSE.md], 9 mouth shapes, CPU, `-r phonetic` recogniser for non-English (less precise) [snippet]. Usable as a language-agnostic expected-closure oracle (shape A = P/B/M).
- NeuroSync (61 ARKit + 7 emotions, MIT for <1M USD revenue) [snippet]. FaceFormer, EMOTE, Media2Face, UniTalker: not checked this session.

## 5. Local voices (research use; NC licences are OK for experiments, not product)

| Model | Licence | Spanish | Clone | Size/HW | Notes |
|---|---|---|---|---|---|
| Kokoro-82M v1.0 | Apache-2.0 | 3 voices (ef_dora, em_alex, em_santa) | no (not stated) | 82M, VRAM not stated | tiny, fixed voices |
| Qwen3-TTS 0.6B/1.7B Base | Apache-2.0 | yes (10 langs) | 3 s | 0.6B card says 0.9B; examples bf16 + FlashAttn2 (Turing 2080S lacks bf16: use fp16 [inference]) | strongest candidate |
| Chatterbox Multilingual v3 | MIT | yes (23+) | yes (~10 s) | 500M | repo retired Aug 2026, PerTh watermark |
| Pocket TTS (Kyutai) | not stated on README (snippet: CC-BY-4.0) | yes | WAV | ~100M, CPU 2 cores | easy EUR 0 |
| XTTS-v2 | CPML (non-commercial per secondary sources) | yes | 6 s | VRAM not stated | Coqui defunct (not read) |
| F5-TTS | code MIT, weights CC-BY-NC | not stated (Emilia ZH/EN) | yes | VRAM not stated | weak for Spanish |
| Piper | original MIT repo archived Oct 2025; current GPL-3.0 [snippet] | es voices exist (not verified) | no | CPU | robotic-ish |

All quality statements are unverified by listening; audio from these must be listened to by the owner.

## Ranked experiment list
1. T1 mux-chain control (real clip through MuseTalk's ffmpeg commands, wav and mp3).
2. T3 SyncNet calibration with +-1/2 frame and +-20 ms shifts, sub-frame parabola; also score a LatentSync clip for comparison.
3. T2 chunk-shift sweep (-1, -0.5, 0, +0.5, +1 frame) on MuseTalk, read offset, closure, blind look.
4. E4 voice matrix: same sentences, edge-tts vs Kokoro vs Qwen3-TTS vs Chatterbox-ML vs human; level-normalise; offset, closure, silent-leak.
5. E5 independent lag: cross-correlate mouth-gap with audio energy envelope, real vs generated.
6. E6 audio-controls: speed 0.85/1/1.15, leading silence 0/0.5/1 s, 16 vs 24 kHz path, added noise.
7. E7 Rhubarb phonetic as expected-closure oracle per language; compare to measured closure.
8. E8 linear probe on Whisper-tiny hidden layers (bilabial vs not, ES vs EN, forced-aligned labels): if probe is equally good in Spanish, the loss is in the UNet/data, not the encoder.

## Most likely cause of +1 frame (ranking, all [inference])
1. Residual offset in MuseTalk training data (no public shift step, loose filter) learned by the net.
2. Our/ffmpeg mux chain (AAC priming, mp3 decoder delay, edit lists) - T1 decides.
3. SyncNet integer rounding of a true ~0.5-1.4 frame offset on blurry/tight-pasted mouths.
4. Off-by-one or fps handling in our cached pipeline (check input is exactly 25.000 fps; int(fps) truncation).
5. Whisper window centre (+10 ms): negligible and train/test-consistent.
