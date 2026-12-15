# Voice cloning, personalisation, and where compute lives (2026-12-16)

Tags: **[measured]**, **[secondary]** (blog/marketing/aggregator), **[paper]**, **[assumption]**.
User goal (their words, summarised): the customer uploads their own videos/audio; the platform copies THEIR voice with proper intonation and lip-syncs it, in Spanish too. Phone does part, cloud does the heavy part. Worry: "then we're just like everybody else".

## 1. The product is three separate models, not one
1. **Voice** (text -> speech in the person's voice, with their intonation). Lip-sync models don't do this at all.
2. **Lip-sync** (re-draw the mouth to match that audio). This is what we tested (MuseTalk).
3. **Likeness/consistency** (same face, same look). Comes mostly free from lip-syncing a REAL clip of the person (our approach), unlike full avatar generation.

The Spanish "bad voice" problem the user heard is #1, and it also affects #2's score (see experiment in section 5).

## 2. Open voice-cloning models with Spanish (licence matters for a product)
All **[secondary]**: aggregator blogs, must verify each model card before building on it.
| Model | Spanish | Cloning | Licence (claimed) | Note |
|---|---|---|---|---|
| Qwen3-TTS (Alibaba) | yes (10 langs) | zero-shot ~3 s clip, streaming | Apache-2.0 | Clearest licence + Spanish. First to test. |
| Chatterbox multilingual (Resemble) | claimed among 23 langs | zero-shot, cross-language | MIT | Spanish not explicitly confirmed in what I read. |
| OpenVoice V2 | yes | tone-colour cloning | MIT | Older, but cheap and commercial-OK. |
| XTTS-v2 (Coqui) | yes | 6 s clip, 17 langs | CPML = non-commercial; company shut down; one source disagrees | Fine for research only. |
| F5-TTS | base is EN/ZH | zero-shot | weights CC-BY-NC | Spanish via community fine-tunes only. Non-commercial. |
| IndexTTS | lists Spanish | zero-shot | custom (bilibili) licence | Read terms first. |
| Edge-TTS (what we used) | yes | NO cloning | unofficial use of Microsoft online service | Research only. Not for a product. |

## 3. Zero-shot vs fine-tuning for "sounds like me, with my intonation"
- A few seconds of reference is enough for **timbre** on typical speech; zero-shot models also copy the **prosody of the reference clip**, which is not always what you want for new text [paper: 2611.19787].
- Evidence on "10 minutes of fine-tuning vs zero-shot" is thin: one paper has zero-shot beating fine-tuning on similarity up to ~5 min of data, with fine-tuning gains growing with more data [paper, Mega-TTS 2, loosely worded]; another found 30 min of fine-tuning matches a from-scratch model trained on 27 h [paper]. Vendor guidance: fall back to ~1 min of fine-tuning when zero-shot struggles with unusual voices/recordings [secondary].
- Reading: start zero-shot (cheap, instant), measure similarity + naturalness, then try a small per-customer fine-tune only if the gap is visible. **[assumption: the crossover for Spanish and a real-estate speaking style has to be measured]**.
- Per-customer fine-tune is a cloud job (needs a decent GPU), not a phone job.

## 4. What do HeyGen / Higgsfield do (public info only)
- HeyGen: "Instant Avatar"/"Digital Twin" built from roughly 15-30 s of footage, a live consent recording, voice cloning claimed for 177+ languages with phoneme-level lip-sync; no public detail on how the voice is cloned [secondary: HeyGen marketing pages]. A short clip suggests light adaptation/zero-shot rather than heavy per-user training **[assumption]**.
- Higgsfield: lip-sync studio offers several third-party video models (Veo 3.1, Kling lipsync, Wan Speak); "Soul ID" keeps a character consistent; the technical method (fine-tune vs reference conditioning) is not described publicly [secondary].
- So: neither publishes "we train on how the person talks"; what is public looks like short reference clip + strong pretrained models. We can't copy what isn't public, but the same recipe (strong pretrained + short reference) is within reach.

## 5. "Aren't we just like everybody else if the heavy part is in the cloud?"
Honest answer: **yes on architecture**. Phone capture + cloud GPU is what every competitor does. Compute location is not the moat. Candidate differences that don't depend on secret tech:
1. **Price per clip.** Our measured laptop numbers (about 1-4 min per 5 s clip on a 2080 Super) suggest a cloud GPU clip costs cents **[assumption: not measured on a cloud GPU]**. Our E1/E2 ideas (spend compute only on lip-critical chunks, redo only bad chunks) are about lowering that further.
2. **Spanish + real-estate quality.** Open lip-sync models are English/Chinese-heavy (papers) and our Spanish scores are lower than English **[measured]**; but we have NOT yet separated "model is bad at Spanish" from "the TTS voice was bad" (experiment below). If Spanish really is a gap, a Spanish-focused adapter/fine-tune is the one place a small team could plausibly beat general-purpose products.
3. **Workflow**: listing photos/text -> finished video, not a generic avatar tool.

## 6. Experiments log
- Voice experiment (in progress): same Spanish text through 6 voices (Elvira = what we used, Ximena, Dalia, Alvaro, Ava-multilingual, Emma-multilingual) on a neutral still, MuseTalk fp16, scored with SyncNet. Result is added to `02-musetalk-results.md` when done.
