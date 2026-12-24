# J1: Free local voice cloning, English + Castilian Spanish - 2026-12-24

Read-only research. Nothing was downloaded, installed or run. It adds to `F2_voice_quality_open_tts.md` (21 Dec); it does not repeat it.

**Tags:** [read page] = I opened the page, API answer or paper. [snippet] = only seen in search results. [inference] = my own reasoning. [F2] = taken from our earlier note.

**Words used here**
- *Reference*: the short recording of the person that the model copies.
- *WER*: share of wrong words when a speech recogniser listens to the result. Lower is better.
- *Similarity*: automatic score for "same speaker". Higher is better. It is not a human opinion.
- *Q8, fp16, bf16, fp32*: number formats. Q8 is the smallest file, fp32 the most precise. Our card (Turing) has no native bf16.
- *GGUF*: model file format for small C++ programs that need no Python.

---

## 0. Bottom line

1. **Test first: VoxCPM2, then Qwen3-TTS 1.7B, then ZONOS3-Mini.** All three are Apache-2.0, do Spanish, and have a version small enough to try on 8 GB. Ming-3.0-tts-0.5B (MIT) is fourth, mainly for English.
2. **One program can run all four on Windows without Python:** audio.cpp (Apache-2.0, ready-made Windows builds, with a web page as interface). This is the biggest practical find. I have not run it.
3. **Nobody has published a listening test for Castilian.** For Spanish, all rankings here rest on automatic scores and on user reports. Our own ears must decide.
4. **The recording matters as much as the model.** A quiet 6-15 s piece, same language, same mood as the video, with its exact transcript, is the best-supported lever.
5. **Correction to F2:** F2 said Qwen3-TTS in fp16. On Turing cards fp16 is reported to crash. Use Q8 GGUF, or the 0.6B model in fp32.

---

## 1. Which models to test

### 1.1 Shortlist

| | VoxCPM2 | Qwen3-TTS 1.7B-Base | ZONOS3-Mini | Ming-3.0-tts-0.5B |
|---|---|---|---|---|
| Released | Apr 2026 | Jan 2026 | 9 Nov 2026 | repo 22 Sep, news Oct 2026 |
| Licence on card | apache-2.0 | apache-2.0 | apache-2.0 | mit |
| Original size | 4.96 GB | 4.54 GB | 1.82 GB (PyTorch file) | 3.00 GB |
| Small Windows file | Q8 2.96 GB | Q8 2.70 GB | 1.16 GB (3 files) | Q8 1.74 GB, bf16 3.00 GB |
| Spanish | yes, 30 languages | yes, 10 languages | yes, 43 languages | yes, 7 languages |
| Output | 48 kHz | 24 kHz | 44.1 kHz | 44.1 kHz |
| Transcript of reference | optional, recommended | recommended | not needed in default mode | recommended |
| Evidence near our card | **RTX 2060, Windows 10** | Q8 peak 6.4 GB in one report | runs in a browser | RTX 2080 Ti 22 GB, Linux; RTX 4070, Windows |

All licences and sizes [read page: Hugging Face API, 24 Dec 2026]. Spanish support [read page: cards].

### 1.2 Why this order

**1. VoxCPM2**
- Only shortlisted model with a user report on our card family: RTX 2060, Windows 10, about 30 subtitle lines in about 4 minutes [read page: issue 213].
- Highest similarity of the shortlist on clean Spanish with a transcript: 87.0 (Qwen 84.6) [read page: ZONOS3 paper].
- The maintainer says that the transcript mode copies the accent, rhythm and pronunciation of the reference [read page: issue 321]. That is what we want for Castilian.
- In its makers' own double-blind test (50 listeners) it ties with the others on naturalness: VoxCPM2 4.78, Qwen 4.80, Fish S2 4.77, IndexTTS2 4.78 [read page: report]. This is a vendor test. The useful message is "no clear winner".
- Bad news: fp32 and bf16 sounded different in Spanish cloning for one developer, including the accent [read page: PR 405]. fp32 needs 13.4 GiB, so we cannot use it. Whether Q8 changes the accent is unknown.

**2. Qwen3-TTS 1.7B-Base**
- Fewer wrong words than VoxCPM2 in Spanish: 2.26% against 3.21% clean, 2.25% against 2.66% on noisy real clips [read page: ZONOS3 paper].
- Very widely used (about 4.5M downloads listed) [read page].
- Problems: random change of voice (about 20% of takes for one user) [issue 80], the end of the reference leaking into the start in Spanish [issue 341], faster and faster speech in long texts [issue 239] [all read page].
- No open successor found. Newer Qwen voice models seem to be API only [inference from the public model list].

**3. ZONOS3-Mini**
- Newest and smallest. Best similarity on noisy Spanish clips *without* a transcript: 77.0, against Qwen 65.9 and VoxCPM2 70.4 [read page: its makers' paper, so be careful].
- Can be tried in a browser with nothing installed; the makers say it computes on the visitor's own graphics card [read page]. Good for "other people should be able to run it".
- Default mode copies the voice but not the exact way of speaking [read page]. The mode that uses the raw clip needs 6.74 GB of files [read page].
- User reports are few. One says volume drifts or falls [read page: issue 12].

**4. Ming-3.0-tts-0.5B**
- Best open model in the only independent blind *cloning* arena: 1074 points. Chatterbox has 935, XTTS v2 836 [read page: Artificial Analysis]. This arena is **English only**. Qwen, VoxCPM2 and ZONOS3 are not in it.
- Its own card admits that similarity is a weak point [read page]. Spanish similarity in its own table: 0.763 against 0.836 for VoxCPM2 [read page].
- User reports: muffled sound that grows with length (#24), cut endings (#9), silent gaps (#11), squealing (#5, partly fixed) [read page]. The makers suggest a clean reference of about 6 s.

### 1.3 The Spanish numbers

From the ZONOS3-Mini paper [read page: arXiv 2611.16525]. It is a competitor's benchmark, but it scores all systems in the same way. Each cell: WER % / similarity.

| Model | Clean ES, with transcript | Clean ES, without | Noisy ES, with | Noisy ES, without |
|---|---|---|---|---|
| Real recordings | 2.89 / - | | 5.08 / 78.9 | |
| VoxCPM2 | 3.21 / 87.0 | 3.70 / 74.8 | 2.66 / 76.8 | 2.41 / 70.4 |
| Qwen3-TTS 1.7B | 2.26 / 84.6 | 1.77 / 68.2 | 2.25 / 76.4 | 1.35 / 65.9 |
| ZONOS3-Mini | | 2.13 / 83.8 | | 1.86 / 77.0 |
| CosyVoice3 | 4.15 / 88.6 | | 2.81 / 80.6 | |
| MOSS-TTS v1.5 | | 2.52 / 83.4 | | 3.00 / 71.2 |

How to read it:
- Real people score *worse* than several models on WER. So below about 5%, WER says nothing about quality [inference].
- Giving the transcript lifts similarity a lot: Qwen 68 to 85, VoxCPM2 75 to 87.
- A small blog test (10 sentences per language, Latin American Spanish, automatic scores) ranks them differently [read page: Soniqo]. Rankings are not stable.

### 1.4 Castilian accent

- No listening test for Castilian found, for any model [searched]. Common Spanish test sets are Latin American (FLEURS is es_419) [read page].
- Qwen's *VoiceDesign* model (no reference) gave a Latin American accent 4 times out of 4 when asked for Madrid [read page: issue 411]. This is not the cloning model, but it shows which way Qwen leans.
- For VoxCPM2 and Qwen, the reference's accent carries over, also into another language [read page: VoxCPM 321, Qwen 134]. So: **Spanish reference for Spanish, English reference for English.**
- Automatic speaker scores can miss accent errors. A Mandarin study found that listeners notice accent differences which those scores do not show [read page: arXiv 2604.01562 abstract].
- Small thing to know: a community Castilian fine-tune of Pocket TTS exists (cc-by-4.0, 1.34 GB, gated, 24 kHz, runs on a processor) [read page]. No independent user report found. Possible light fallback.

### 1.5 The Windows route: audio.cpp

[read page: README, docs, release list, model licence list]
- Code: Apache-2.0. Version 0.9.8 (8 Dec 2026) has ready-made Windows builds for CUDA 12.4, CUDA 13.3, Vulkan and processor only.
- It includes a local web page (`audiocpp_server --ui --ui-management --backend cuda`). No Python needed.
- Supports VoxCPM2, Qwen3-TTS, ZONOS3-Mini, Ming 0.5B, Chatterbox, CosyVoice3, Whisper-type recognisers and MeanVC2.
- A maintainers' note says the CUDA 12.4 build covered card generations from sm_70 up [read page: PR 682]. Ours is sm_75, so it should work [inference].
- **VoxCPM2 detail:** the full copy-the-delivery mode is off by default. Add `--request-option ultimate_clone=true` together with the transcript [read page].
- **Memory:** Qwen peaked at 7.9 GB (16-bit) and 6.4 GB (Q8) in their report; one long-text route reached 8.1 GB with Q8 [read page]. So use Q8, short sentences, and no other GPU job at the same time. No VoxCPM2 memory figure found there.
- Not verified: sound quality of the Q8 files against the originals, and any run on an RTX 2080 Super.

If audio.cpp disappoints, use the official Python packages. For VoxCPM2: `pip install voxcpm`, Python 3.10-3.12, `optimize=False` if the compiler step fails on Windows [read page]. For Qwen: **not fp16**. It crashes on RTX 2060, 3060 and 3080 according to users, and a collaborator advises fp32 where bf16 is missing [read page: issue 43]. 1.7B in fp32 is too big for 8 GB [inference]; 0.6B in fp32 should fit (about 4.4 GB of weights) [inference].

### 1.6 Looked at and not chosen

| Model | Reason |
|---|---|
| OmniVoice | Weights are now CC-BY-NC; changed from Apache on 3 Jul 2026 because of training data [read page]. Copies tagged "apache" are not safe. |
| Audio8 Realistic Air | Tagged Apache, but its team says it cannot grant commercial rights for the Fish-derived parts [read page: issue 47]. |
| FireRedTTS3 | Good scores, but the card limits cloning to academic research and licence questions are unanswered [read page]. 20.8 GB. |
| IndexTTS-2.5 | Own licence: commercial use allowed below 100M monthly users, with conditions to pass on to others [read page]. Good pace control. Reserve. |
| CosyVoice3 | Apache-2.0, very high similarity, 2.26 GB as Q8. Reserve number 1. More wrong words in clean Spanish. 8 GB and Windows use not checked. |
| Chatterbox V3, Spain pack | MIT. Low in the English cloning arena (935). Still the only one of these with an official Spain-Spanish pack [F2]. **Keep as reserve if the others sound Latin American.** |
| dots.tts-soar | Apache-2.0, 5.16 GB. Users say slow; more wrong words in Spanish [read page]. |
| MOSS-TTS v1.5 | Apache-2.0 but 17 GB (8B model). |
| ZONOS3-Small | 500 GB. Impossible here. |
| Fish Drama 3 / S2 Pro, Higgs v3, Breeze 2, Phonon multilingual | Non-commercial or custom licences. |

---

## 2. What makes a clone sound fake, and what helps

| Step | Evidence | Verdict |
|---|---|---|
| **Exact transcript of the reference** | Similarity rises by 6 to 17 points in Spanish for Qwen and VoxCPM2 (table 1.3) [read page] | Do it. Strongest number we have. |
| **Reference length** | Similarity stops rising at about 4 s; under 2 s is bad (2608.15690) [read page]. Ming advises about 6 s, VoxCPM 5-30 s [read page] | Choose the best 6-15 s of the recording. The full 60 s is not needed. |
| **Quiet recording** | Noise in the reference is copied into the result (2406.05699) [read page] | Best fix: record again in a quiet room. |
| **Cleaning the noise** | Mixed. Simple cleaning raised the sound score but lowered similarity and slightly raised WER (2406.05699). It helped noisy amateur clips and harmed clean ones (2608.15690) [read page]. VoxCPM's own cleaner works at 16 kHz and may change the voice [read page] | Try raw and cleaned, and listen. Never clean a clean clip. |
| **Same mood as the video** | Makers say transcript mode copies rhythm and style [read page]. No controlled test found | Very plausible. A flat reading should give a flat clone [inference]. |
| **Reference ends in silence, on a full sentence** | Fix reported by Qwen users for leaking words [read page: 341] | Do it. Free. |
| **Short pieces (1-2 sentences)** | Qwen drifts 16.7% faster in long streaming runs, 0% with `non_streaming_mode=True` [read page: 239]. Ming gets muffled with length [read page: 24] | Do it, always under 30 s. Not single words: VoxCPM2 invents sounds there [read page: 357]. |
| **Clean text** | Symbols such as `* - ( )` caused extra sounds in Spanish; capitals get spelled out [read page: 216 and docs] | Write numbers as words. Remove symbols. |
| **Pauses and breaths** | Models offer tags such as [sigh]. No evidence found that adding breaths makes people believe a voice more | Use punctuation. Keep natural gaps when joining. Skip fake breaths. |
| **Several takes, keep the best** | 10 takes cut WER by 9-12%, with no change in similarity or predicted naturalness; no human test (2607.08256) [read page] | Removes mistakes. Not proven to remove the "fake" sound. |
| **Small fine-tune (LoRA) on own voice** | VoxCPM documents 5-10 minutes of audio; about 20 GB of video memory at its example settings; over-training is a common failure [read page] | Not now. Not shown on 8 GB, and the owner has declined training. |

My reading of "sounds fake" [inference]: earlier tries used stock voices with a neutral reading style. A clone of a lively, well-recorded reference attacks this directly. Nobody has measured how much is gained.

---

## 3. Choosing the best take automatically

| Scorer | What it checks | Licence | Agreement with people |
|---|---|---|---|
| Whisper large-v3 (faster-whisper, 3.09 GB) | wrong, missing, repeated words | MIT [read page] | Good for errors, silent on naturalness [inference]. Spanish supported. |
| A second recogniser from another family | same | depends on the model | The ranking depends on the recogniser used, so two families are safer (2607.08256) [read page] |
| Speaker similarity | same voice? | not checked per model | Can miss accent (2604.01562) [read page] |
| UTMOSv2 (4.09 GB for 5 parts) | predicted naturalness | MIT [read page] | Top-two results in the VoiceMOS 2024 challenge [read page]. No Spanish check found. |
| NISQA | predicted quality | code MIT, **weights CC BY-NC-SA** [read page] | Fine for research, not for a product. A Spanish version was described in 2507.01805 [F2]. |
| TTSDS2 | whole system against real speech | not checked | Best of 16 measures in its authors' tests, over 0.50 correlation everywhere (2506.19441) [read page: abstract]. It compares sets of clips, so it cannot pick one take [inference]. |

Main warning: existing naturalness scores have low, sometimes negative, agreement with people for conversations (2603.01467) [read page: abstract]. That study is about two-person talk, not a person speaking to camera, but our clips are closer to talk than to audiobook reading.

**Rule to use:** the computer throws out bad takes; a person picks the winner.
1. Make 4 takes per sentence.
2. Discard a take if a word is wrong or missing in both recognisers.
3. Discard clear outliers in length, loudness or similarity (this catches Qwen's voice changes).
4. Show the best 2 to the person. This also fits the idea of giving users options.

Use UTMOSv2 only to spot broken audio, not to choose between good takes.

---

## 4. Voice conversion (somebody reads, the model changes the voice)

- **Is it more natural than text-to-speech? Not found.** I found no direct human comparison [searched]. It keeps the reader's own rhythm and accent [inference], so it should be strong for Castilian. But somebody must record every script.
- If the same person reads the script, no conversion is needed: simply use the recording. Conversion only helps when *somebody else* reads, or to repair a bad recording [inference].

| Tool | Licence | Size | Note |
|---|---|---|---|
| Seed-VC | GPL-3.0 | about 0.7 GB for v2 | Archived in Nov 2025 [F2]. GPL has strings for a product. Q8 file for audio.cpp 3.1 GB. |
| MeanVC2 | apache-2.0 | 0.67 GB; one 0.34 GB file for audio.cpp | Jul 2026. Built for speed. Card lists English and Chinese only. |
| X-VC | mit | 5.01 GB plus two extra models | Apr 2026. Spanish and Windows not verified. |
| Chatterbox VC | MIT | part of Chatterbox | Also offered in audio.cpp. Quality not checked. |
| Vevo, Vevo2 | non-commercial | | Not for a product. |

[all read page: cards and the audio.cpp list, except where marked]

Verdict: keep it as plan B. If Spanish clones miss the accent, test MeanVC2 or Seed-VC with a Castilian reader.

---

## 5. Synthetic voices and lip-sync

- **No controlled study found** that compares a real and a cloned voice with LatentSync or a similar model [searched]. F2 reached the same result.
- Indirect sign: the ReSyncED human ratings (Wav2Lip era) noted that lip-sync on synthetic speech needed improvement [snippet].
- Automatic sync scores are a weak guide to what people prefer [snippet: 2511.04520]. Judge by eye.
- Sensible settings, all [inference]:
  - Give the lip-sync model the clean voice. Add music afterwards.
  - Normal pace. Reject rushed takes.
  - Remove clicks and noise from pauses; a noisy pause can move the lips.
  - Keep natural short pauses, but avoid long silences inside a clip.
  - Create the final audio first, then the video. Do not stretch the audio later.
- Our own cheap test: same text, real recording against clone, same face, blind choice.

---

## 6. Test plan

### Step 0: the recording (15 minutes, by the owner)
- Quiet room with soft furniture. Phone at about 20-30 cm. No music.
- Talk as in an Instagram video, not as if reading.
- 60-90 s in Castilian and, separately, 60-90 s in English.
- Read the 10 test scripts too. That is the honest comparison ("real").
- The street recording is still useful as the "noisy" case.

### Step 1: downloads (nothing has been downloaded)

| What | File | Size | Licence |
|---|---|---|---|
| Program | `audio-v0.9.8-bin-windows-x64-cuda12.4.zip` | 454 MB | Apache-2.0 |
| CUDA files for it | `audio-v0.9.8-cudart-windows-x64-cuda12.4.zip` | 579 MB | not checked (NVIDIA files) |
| VoxCPM2 | `VoxCPM2-GGUF/voxcpm2-q8_0.gguf` | 2.96 GB | Apache-2.0 |
| Qwen3-TTS | `Qwen3-TTS-12Hz-1.7B-Base-GGUF/qwen3-tts-12hz-1.7b-base-q8_0_v2.gguf` | 2.70 GB | Apache-2.0 |
| ZONOS3-Mini | `backbone-ptq.gguf`, `zac-keep2.gguf`, `spk-encoder.gguf` | 1.16 GB | Apache-2.0 |
| Judge | `Systran/faster-whisper-large-v3` | 3.09 GB | MIT |
| **Total** | | **about 10.9 GB** | |
| Optional: Ming | `ming-3.0-tts-0.5b-bf16.gguf` | 3.00 GB | MIT |
| Optional: VoxCPM2 less compressed | `VoxCPM2-GGUF/voxcpm2-bf16.gguf` | 4.77 GB | Apache-2.0 |

Sources: the first two from the audio.cpp releases page; VoxCPM2 and Qwen from `audio-cpp/audio.cpp-gguf`; ZONOS3 from the `gguf/` folder of `Zyphra/ZONOS3-Mini`; Ming from `audio-cpp/Ming-3.0-TTS-0.5B-GGUF`. The GGUF files for VoxCPM2 and Qwen are conversions by the audio.cpp project, not by the model makers.

Start with the program and VoxCPM2 only (about 4 GB). Add the rest if it runs. If Whisper is already on the laptop, skip the judge.

### Step 2: small first look (about 1 hour)
- 3 Spanish and 3 English sentences, 3 models, 2 takes.
- References: clean 6-15 s with transcript. For VoxCPM2 set `ultimate_clone=true`.
- Spanish sentences must include *z, ce, ci* ("Zaragoza", "gracias", "cinco cocinas") to hear the Castilian sound, plus numbers and a question.
- Stop any model that sounds clearly wrong. One obvious fault is enough.

### Step 3: reference check, with the best 2 models
- Clean recording / street recording raw / street recording cleaned. Same sentences.
- This tells us how much other users' bad recordings will cost.

### Step 4: blind test
- Follow the design and the binding rules in F2 section 5 (30 items per language, real recording as hidden anchor, edge-tts as control). Fix the pass rules before generating.
- F2 bans choosing between takes. Keep that for model against model. Test "best of 4" as its own arm.
- Ask two questions: "Which sounds like a real person?" and, in Spanish, "Is this person from Spain?"
- For the accent use listeners from Spain.

### Step 5: with the lips
- Winner against real recording, same text, same face, LatentSync 1.6, blind choice.

### Ranking

1. **VoxCPM2** - best fit for our card and for copying the accent.
2. **Qwen3-TTS 1.7B-Base** - fewer wrong words, needs several takes because of voice changes.
3. **ZONOS3-Mini** - smallest, easiest for other people, least tested by users.
4. **Ming-3.0-tts-0.5B** - best independent English result, weaker likeness in Spanish.
5. Reserve: CosyVoice3; Chatterbox Spain pack if the accent fails; IndexTTS-2.5 for pace control.

How sure am I? Medium that the winner is among the first three. Low on the order between them. High that licences of the first four allow commercial use as written on the cards.

---

## 7. Not verified

- Castilian accent quality of any model.
- Any run on an RTX 2080 Super, and VoxCPM2's memory use inside audio.cpp.
- Whether Q8 changes voice or accent. PR 405 shows that number format *can* matter for VoxCPM2.
- Time for 45 s of speech on our card. The RTX 2060 report suggests minutes, not hours.
- Whether the training data of the Apache and MIT models was properly licensed. The OmniVoice change shows that a licence can be withdrawn for this reason. Keep a copy of the card and licence on the day of download.
- Licences of speaker-similarity models and of TTSDS2.
- User reports in Spanish for CosyVoice3, ZONOS3 and IndexTTS (GitHub's search limit stopped me).
- Legal duties: see F2 section 3 (EU rules on labelling AI voices). Not updated here.

---

## 8. Sources

**Model pages**
- https://huggingface.co/openbmb/VoxCPM2
- https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-Base and https://huggingface.co/Qwen/Qwen3-TTS-12Hz-0.6B-Base
- https://huggingface.co/Zyphra/ZONOS3-Mini and https://github.com/Zyphra/ZONOS3-Mini
- https://huggingface.co/inclusionAI/Ming-3.0-tts-0.5B and https://github.com/inclusionAI/Ming-3.0-tts
- https://huggingface.co/k2-fsa/OmniVoice
- https://huggingface.co/FunAudioLLM/Fun-CosyVoice3-0.5B-2512
- https://huggingface.co/IndexTeam/IndexTTS-2.5
- https://huggingface.co/FireRedTeam/FireRedTTS3
- https://huggingface.co/dots-studio/dots.tts-soar
- https://huggingface.co/OpenMOSS-Team/MOSS-TTS-v1.5
- https://huggingface.co/Edge0/Audio8-TTS-Realistic-Air
- https://huggingface.co/inferencekey/pocket-tts-spanish-24l-castilian
- https://huggingface.co/Plachta/Seed-VC
- https://huggingface.co/ASLP-lab/MeanVC2
- https://huggingface.co/chenxie95/X-VC
- https://huggingface.co/sarulab-speech/UTMOSv2
- https://huggingface.co/Systran/faster-whisper-large-v3
- https://github.com/gabrielmittag/NISQA

**audio.cpp**
- https://github.com/0xShug0/audio.cpp (README, `docs/tts.md`, `docs/model_licenses.md`, `docs/models/`, `docs/reports/gguf_q8_performance.md`)
- https://github.com/0xShug0/audio.cpp/releases/tag/v0.9.8
- https://github.com/0xShug0/audio.cpp/pull/682 (card generations), https://github.com/0xShug0/audio.cpp/pull/982 (`ultimate_clone`)
- https://huggingface.co/audio-cpp/audio.cpp-gguf and https://huggingface.co/audio-cpp/Ming-3.0-TTS-0.5B-GGUF

**User reports**
- https://github.com/OpenBMB/VoxCPM/issues/ 112, 213, 216, 321, 357; https://github.com/OpenBMB/VoxCPM/pull/405
- https://github.com/QwenLM/Qwen3-TTS/issues/ 43, 80, 134, 239, 341, 411
- https://github.com/inclusionAI/Ming-3.0-tts/issues/ 5, 9, 11, 19, 24
- https://github.com/Zyphra/ZONOS3-Mini/issues/12
- https://github.com/Edge0-AI/Audio8_TTS/issues/47
- https://github.com/FireRedTeam/FireRedTTS3/issues/16

**Papers and tests**
- ZONOS3-Mini: https://arxiv.org/abs/2611.16525
- VoxCPM2 report: https://arxiv.org/abs/2606.06928
- Best-of-N: https://arxiv.org/abs/2607.08256
- Noise in the reference: https://arxiv.org/abs/2406.05699
- Reference length and cleaning: https://arxiv.org/abs/2608.15690
- Accent and clones: https://arxiv.org/abs/2604.01562
- Conversational naturalness: https://arxiv.org/abs/2603.01467
- TTSDS2: https://arxiv.org/abs/2506.19441
- THEval: https://arxiv.org/abs/2511.04520
- Cloning arena: https://artificialanalysis.ai/text-to-speech/leaderboard/controlled-voice
- Soniqo blog: https://soniqo.audio/blog/voice-cloning-benchmarks
- VoxCPM guide: https://voxcpm.readthedocs.io/en/latest
