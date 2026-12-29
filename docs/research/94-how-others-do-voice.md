# 94. How others do the voice, and what we should try next (29 December 2026)

Question: why does ElevenLabs feel better, how do rivals make voices, and which experiments are worth our time?
Nothing was installed or run for this. Docs 64, 67, 68, 72, 79, 85, 86, 88 to 91 were read first.

**Marks.** [R] page read (through a reading tool that summarises, so small slips are possible). [P] paper text read by me in full or in the parts quoted. [S] only a search summary, not opened. [G] my guess or my own sum. [us] our own docs.
**Words.** *Clone* = copy of a voice. *Sample* = the recording it is copied from. *Elo* = points from blind votes; 100 points more = wins about 64 % of pairs. *Add-on* = small extra file on top of a model (LoRA). *DPO* = training on pairs "this take is better than that one". *Judge* = a model that listens and says which take is better.

## 1. Why ElevenLabs feels better, in ten lines
1. **Our model imitates the sample; theirs acts out the text.** The makers of our model say so themselves: a sample with little melody gives flat speech even when the text asks for more. [P] [arXiv 2611.19787](https://arxiv.org/abs/2611.19787), Alibaba, 15 Nov 2026
2. That paper uses exactly our model. Retraining on "better take / worse take" pairs raised its emotion score from 18.5 to 81.2. **The weights are not released, only sound samples.** [P]
3. **Labels, not only size.** ElevenLabs' boss: the big part was annotating *how* things were said, with thousands of paid annotators and voice coaches. [R] [TechCrunch, Sept 2026](https://techcrunch.com/2026/09/24/twenty-minutes-with-the-ceo-of-elevenlabs-now-reportedly-valued-at-22-billion/)
4. **Hours are not the gap:** our model had over 5 million hours [P] [arXiv 2601.15621](https://arxiv.org/abs/2601.15621), Fish S2 over 10 million [R] [arXiv 2603.08823](https://arxiv.org/html/2603.08823v2).
5. **Context.** They say v4 reads the whole scene, not single lines. [R] [ElevenLabs](https://elevenlabs.io/blog/eleven-v4) We make every line cold.
6. **Taste training.** HeyGen adds a last step where a judge, then people, pick the more expressive take. [P] [HeyGen report](https://dynamic.heygen.ai/www/research/introducing-heygen-voice/heygen-voice-scene-aware-voice-cloning-for-talking-videos.pdf)
7. **Sound finish.** Ours leaves the model at 24 kHz and gets only a volume change and a peak limiter (`build.py`) [us]. HeyGen makes 44.1 kHz [P] and sells "balances speech dynamics" as a button [R] [help page](https://help.heygen.com/en/articles/16139180-advance-voice-settings).
8. **"Like me" and "like a pro" pull against each other, for everybody.** In HeyGen's test the version closest to the sample lost on "good narrator" and the other way round [P]. In the Alibaba paper rated likeness fell from 4.00 to 3.80 as expression rose [P]. So part of our missing 20 % is a trade, not a bug.
9. **Closable for free:** sound finish, context, a livelier reader for some lines, a better judge of takes. **Partly:** right tone for the meaning.
10. **Not closable for free now:** their labelled data. ElevenLabs is also no longer the top: 12th in the cloning arena today (section 4), and people cloning **their own** voice picked HeyGen over it in 62 % of 8,332 votes (HeyGen's own test) [P].

## 2. Competitors
| Who | Whose voice | What they ask of the person | Controls and finish |
|---|---|---|---|
| **HeyGen** | Own model since 2026: 42 % of its speech; ElevenLabs 40 %, Cartesia 7 %, Fish 3 % [R] [post](https://www.heygen.com/research/how-a-video-company-built-the-no-1-voice-model) | one everyday recording, up to 60 s used [P] | tags, delivery style, "Enhanced Voice"; two modes: near the sample, or fitting the scene [P][R] |
| **Captions / Mirage** | Own model, 44.1 kHz [R] [blog, Dec 2025](https://www.captions.ai/blog/shaping-voices) | 1-minute script to read [S] [help](https://captions.ai/help/docs/audio/voiceover) | description in words |
| **Argil** | Own-brand voices (maker not named) or your ElevenLabs account [R] [docs](https://docs.argil.ai/resources/voices-and-provoices.md) | 20 s to 5 min **in the energy you want** | stability, similarity, style; **they advise speed 1.05 to 1.1 for livelier videos** |
| **Synthesia** | Has its own model [S] [page](https://synthesiaresearch.github.io/express-voice), but the help page says clones use ElevenLabs [R] [help](https://help.synthesia.io/en/articles/9770805-why-is-my-accent-not-being-captured-in-my-voice-clone) | | accents may get lost |
| **Tavus** | Picks a provider by itself; Cartesia or ElevenLabs by choice [R] [docs](https://docs.tavus.io/sections/conversational-video-interface/pal/tts.md) | | speed 0.7 to 1.2, emotion |
| **Creatify** | Not named [R] [page](https://creatify.ai/features/ai-voice-cloning) | a phone video, 10 s or more | language |
| **Hedra** | ElevenLabs [R] [page](https://www.hedra.com/models/audio/elevenlabs/voice-clone); also MiniMax [S] | one clip | |
| **Higgsfield** | Shows ElevenLabs v3 [R] [page](https://higgsfield.ai/voice-cloning) | 10 s to 2 min | speed, pitch, style, **up to 4 takes to choose from** |

**Lesson:** most rent ElevenLabs. The one that built its own put its last training step into expression, and tests on people hearing **their own** clone.

## 3. What voice companies have published
| Who | Facts (their own claims in *italics*) |
|---|---|
| ElevenLabs | Quick clone copies nearly everything it hears: speed, melody, breath, noise; energetic in, energetic out; 1 to 2 minutes, steady tone [R] [docs](https://elevenlabs.io/docs/eleven-creative/voices/voice-cloning/instant-voice-cloning). v4: *new architecture, 10 s is enough, preferred by about 75 %*; no word on training [R]. Text must carry the feeling: punctuation, tags; a tag cannot turn a shouting voice into a whisper [S] [docs](https://elevenlabs.io/docs/best-practices/prompting/eleven-v3) |
| HeyGen | Five steps. Rewards for right words + likeness, then taste pairs for a small add-on whose strength can be turned up or down. A finished take is kept as "anchor" for the next lines, with the sound just before as context [P] |
| Fish S2 | Rewards for right words, clean sound, likeness [R]. Research licence [R] [list](https://raw.githubusercontent.com/0xShug0/audio.cpp/main/docs/model_licenses.md) |
| Inworld TTS-1 | 1 million hours raw, 200,000 filtered; rewards: words, likeness, clean sound; 8 tries per text in training [R] [arXiv 2507.21138](https://arxiv.org/html/2507.21138v1). TTS-2 also hears the earlier sound [S] [blog](https://inworld.ai/blog/realtime-tts-2) |
| MiniMax | Copying **without** the transcript lets the text decide the melody; with it, the sample's manner is copied more strictly [S] [demo page](https://huggingface.co/spaces/MiniMaxAI/MiniMax-Speech-Tech-Report/blob/main/index.html). Fits our trials 27 and 28 |
| Sesame | Single sentences: listeners cannot tell copy from human. **With 90 s of context they prefer the human** [R] [research](https://sesame.com/research). So the flaw is fit, not sound |
| Cartesia | *rebuilt data, model, training*; no details [R] [blog](https://cartesia.ai/blog/sonic-3.6/) |
| Google | "Scene" and "director's notes" before the text, 200+ tags [S] [guide](https://ai.google.dev/gemini-api/docs/speech-generation) |
| Hume, Resemble, PlayHT, Microsoft, OpenAI | One quick look only; nothing useful found on why their voices sound alive. An open gap, not a finding |

**Warning from research:** rewarding only "right words" makes speech monotone; a few hundred human choices repair it [R] [arXiv 2509.18531](https://arxiv.org/abs/2509.18531). Our picker also starts with right words and likeness, both of which favour safe, flat takes [G].

## 4. Blind arenas, read 29 December 2026
**Cloning arena** (every system copies the same 8 English voices; votes on sound, **not** on likeness) [R] [Artificial Analysis](https://artificialanalysis.ai/text-to-speech/leaderboard/controlled-voice)

| Model | Elo | Free to use in a product? |
|---|---|---|
| QwenAudio4-TTS-Preview (first) | 1265 | closed |
| HeyGen Voice | 1190 | closed |
| Eleven v4 | 1159 | closed |
| Eleven v3 | 1074 | closed |
| **Ming-3.0-tts** | **1072** | **yes, MIT** ([maker's answer](https://github.com/inclusionAI/Ming-3.0-tts/issues/19)) [R] |
| Fish Drama 3 | 1071 | only under a yearly sales limit; voice services need a licence [S] |
| Breeze TTS 2 | 1017 | no [S] |
| Chatterbox | 934 | yes, MIT |

Ming would win about 38 % of pairs against Eleven v4, Chatterbox about 21 % [G, from the points].
**Our model is not in this arena.** In the other one (makers' own voices) "Qwen3 TTS" has 931 against 1344 for Eleven v4 [R] [page](https://artificialanalysis.ai/text-to-speech/leaderboard/selected-voice). Another voice and perhaps another version, so a hint only.
Others: Hugging Face TTS Arena V2 ranks could not be read. No useful Hacker News thread found. Reddit not opened. One podcaster who used both: Qwen3 had "flat intonation, uniform rhythm" and they went back to ElevenLabs [R] [blog, April 2026](https://akitaonrails.com/en/2026/04/09/how-elevenlabs-was-not-killed-by-qwen3-tts/).

## 5. The eight experiments, best first
All use the program already on the laptop: its model list has `dots_tts`, `ming3_tts`, `seed_vc`, `chatterbox` and `sidon` [us, looked up]. 48 GB of disk is free. Times and graphics memory on our card are guesses unless marked.
**Same test for all:** 10 opening lines (or the lines named), 3 random starts, 30 takes a way, against the present voice. Count words right, likeness, melody span, middle pitch, words a minute. **Gate:** at most 2 fewer right than now, likeness at most 0.05 lower, middle pitch 100 to 125 Hz for the owner. Then the ear, at most 30 s, blind, **same loudness**: "which would you post, and is it you?"

### 1. A livelier reader: dots.tts
- **Why:** same sample, same judge, emotional texts: dots.tts base 72.7 %, SOAR 63.9 %, **our model 39.8 %** [P] [arXiv 2606.07080](https://arxiv.org/pdf/2606.07080), table 5. (Its makers' table; the row for our model is read from the order of a scrambled table. Judge = Gemini, not people.)
- **Run:** `DotTTS-SOAR-GGUF/dots-tts-soar-q8_0.gguf`, 2.96 GB [R], Apache 2.0, from `audio-cpp/audio.cpp-gguf`. Sample about 10 s with transcript, as its [README](https://github.com/studio-dots-ai/dots.tts) says. Output 48 kHz.
- **Cost:** peak 5.6 GB for clips under 10 s at full size [R]; less at Q8. 30 takes in 5 to 10 minutes [G].
- **Expect:** clearly more life in exciting lines. **No** gain on questions (47 % against 49 %), worse on hard names (16 % against 30 %) [P]. Spanish: 1.27 % wrong words, likeness good [P]; accent of Spain unknown, so check th.
- **If SOAR is only a little better:** the base version is the lively one, but it is not packed; packing it ourselves is the next step.
- **Drop if:** gate missed, or the owner says "not me" (as with VoxCPM2 and IndexTTS).

### 2. Acted take, brought to the person's pitch and pace, then turned into their voice
- **Why:** Alibaba used this very step (Seed-VC) to make its lively training examples, because it changes the voice colour and keeps the melody [P]. We did it once: way `vc` of trial 27 **passed our rule and nobody ever listened to it** [us].
- **What was missing:** the excited takes were too high and slow. The owner rejected `v14` for being soft and unlike them (143 to 181 Hz; they speak at 109 to 115). So move pitch to the person's middle and speed to 190+ words a minute **before** converting.
- **Run:** the 30 `we` takes in `voice/t26` exist. Pin them, convert with (a) CosyVoice3, on disk, (b) Chatterbox, MIT, Q8 2.09 GB, (c) Seed-VC, Q8 3.12 GB, **GPL**, for comparison only. New acted takes: ask for "telling a friend something surprising", not "very excited".
- **Cost:** 3 to 5 GB, under 40 minutes [G]. **Expect:** likeness near 0.77 with real life in it.
- **Weak point:** Seed-VC's melody gets less stable when the target sample has a strong style of its own [R] [arXiv 2508.04996](https://arxiv.org/html/2508.04996).
- **Drop if:** it still sounds acted. Then the actor is the problem, not the conversion.

### 3. Sound finish ("punchy")
- **Why:** we do nothing here. Evidence is modest: 130 listeners preferred moderate compression to none at equal loudness, but with **music** [S] [JAES 2017](https://www.aes.org/e-lib/browse.cfm?elib=19170). No test on short videos found. Heavy compression sounds lifeless [S].
- **Run:** ffmpeg on finished lines, no graphics card: cut below 80 Hz, minus 2 dB at 300 Hz, plus 2 dB at 3.5 kHz, gentle compressor (3:1, about 4 dB at work), de-esser, then -14 LUFS as now. Ways: now / finish / finish + speed 1.07. (Values are my starting point [G].)
- **Speed must be set before the lips are made; the rest can come after.**
- **Cost:** 20 minutes. **Drop if:** the owner hears no difference at equal loudness.
- **On loudness:** -14 LUFS is right for YouTube; TikTok and Instagram publish no number [S].

### 4. Give every line a running start: the last good take as context
- **Why:** our trial 40: the last thing in the sample decides the manner. HeyGen does the same with its "anchor" [P]. With our model, listeners preferred copies from a lively sample to those from a flat one, 76 % to 19 % [P].
- **Run:** present model, nothing to download. Sample = real recording (12 s) + the previous line's chosen take. Second way: sample = the piece of the person's own 100 s that best fits the line ([idea](https://arxiv.org/abs/2409.18512) [R]). Third: the whole story in one go, then cut. Use 5 story bodies, not openings.
- **Differs from before:** in trial 34 the run-up was a made-up sentence; in trials 31 and 32 copies **replaced** the real sample and likeness fell. Here the real sample stays.
- **Cost:** as now, about 20 minutes. **Expect:** small to medium gain in flow.
- **Drop if:** likeness falls from line to line (check line 5 against line 1).

### 5. A listener that knows what the sentence means
- **Why:** aims straight at "one word has the wrong tone". Our measures see pitch, not meaning. Gemini 2.5 Pro agreed with people on 80 % of pairs about melody that fits the text [P]. On plain naturalness Gemini 2.5 Flash stays under 70 % [S] [SpeechJudge](https://arxiv.org/html/2511.07931v2).
- **Run:** first on known cases: the `v17` opening and other lines the owner complained about, hidden among liked ones. Question: "which word has the wrong tone for the meaning?" Then let it choose among 12 takes.
- **Needs the owner:** a key, and a yes to sending voice clips to Google. Outside Europe the free service may be used for training and read by people; an app for users in the EU needs the paid service [R] [terms](https://aistudio.google.com/docs/terms). So an option for people who connect their own AI, never a silent default.
- **Free judges to run at home: none fits.** SpeechJudge: non-commercial, 11B [R] [card](https://huggingface.co/RMSnow/SpeechJudge-GRM). REAL-Judge: weights only promised, not trained on English yet [P] [arXiv 2611.12406](https://arxiv.org/abs/2611.12406). The emphasis detector of [arXiv 2606.27717](https://arxiv.org/abs/2606.27717) knows Spanish, but no download was found [S].
- **Drop if:** it misses more than a third of the known faults.

### 6. Ming-3.0-tts, plain copy
- **Why:** best free model in the only independent cloning arena. English only there.
- **Run:** `ming-3.0-tts-0.5b-q8_0.gguf`, 1.74 GB [R], MIT, `audio-cpp/Ming-3.0-TTS-0.5B-GGUF`. **Sample 5 to 8 s**, longer ones got cut off ([issue 9](https://github.com/inclusionAI/Ming-3.0-tts/issues/9)) [R]. Write numbers as words.
- **Do not use its emotion switch:** users report it loses the copied voice; no answer from the makers ([issue 15](https://github.com/inclusionAI/Ming-3.0-tts/issues/15)) [R].
- **Cost:** about 3 GB, 10 minutes [G]. **Drop if:** likeness misses the gate. Its makers call likeness its weak side [R].

### 7. Clean and widen the person's recording with a trained restorer
- **Why:** doc 91 left this open. Noise and echo cost us 0.06 to 0.18 likeness. Also worth trying on good samples and on our 24 kHz output, for a brighter sound.
- **Run:** `Sidon-GGUF/sidon-v0.1-f32.gguf`, 0.98 GB [R], MIT. Repeat trial 42 with its ways `n5`, `n15`, `echo`. **Expect:** some repair; in its paper it helped as cleaner of *training* data [S] [arXiv 2509.17052](https://arxiv.org/abs/2509.17052).
- **Drop if:** it wins back less than half (the rule of doc 91), or changes the person.

### 8. One "expression" add-on for everybody, trained once by us
- **Why:** the only real cure for line 1 of section 1. With 20,000 pairs over 500 voices the emotion score went 18.5 to 66.8 in the first step alone [P].
- **Small trial:** 200 to 300 pairs from our own takes (liveliest right take against flattest right take, same line, many free voices), then the training set-up of trial 41 (5.8 GB, about a minute a run). Our program loads such add-ons with adjustable strength [R] [docs](https://raw.githubusercontent.com/0xShug0/audio.cpp/main/docs/lora.md).
- **Not under an hour:** pairs need a night; only the test is short. **Needs the owner's yes** (earlier rule: no own model training).
- **Do not use Gemini's voices or judgements as training material:** its terms forbid building competing models [R].
- **Drop if:** likeness falls by more than 0.05 at half strength, or life does not rise on voices it never saw.

**Order to run:** 3 (20 minutes, nothing to download), 2a (takes exist), 1, 4, 6. Then 7. 5 and 8 wait for the owner.

## 6. What not to spend time on
- **RVC:** its makers want at least 10 minutes of speech [R] [README](https://raw.githubusercontent.com/RVC-Project/Retrieval-based-Voice-Conversion-WebUI/main/README.md); we have 100 s.
- **Models we may not ship:** Breeze 2, Fish S2, Higgs v3, Voxtral, Vevo2, OmniVoice (non-commercial or research) [R] [list](https://huggingface.co/audio-cpp/audio.cpp-gguf/raw/main/README.md). Scenema: weights under the LTX-2 licence, not MIT as one news page says [S].
- **Louder or higher words by hand.** Fixed pitch and loudness boosts sound natural only sometimes [P] [arXiv 2610.39427](https://arxiv.org/abs/2610.39427); our trial 34 found little too.
- **Repairing one word with an editing model:** dots.tts.edit knows English and Chinese only [R] [card](https://huggingface.co/dots-studio/dots.tts.edit). A new take is simpler.
- **Instructions for our present model:** its copy mode never reads them [R] [discussion 38](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice/discussions/38).
- **Chasing a higher likeness score.** It is already at the level of the real person (doc 68).

## 7. Corrections to our earlier docs
- **Doc 89** says nothing public exists on ElevenLabs' data. There is: annotation of *how* things are said (section 1, line 3).
- **`lit/J1`** set dots.tts aside as slow and weak in Spanish. Its makers' table gives Spanish 1.27 % wrong words (ElevenLabs 1.08 %) [P], and J1 did not weigh its emotion score. It deserves a test.
- **Doc 90** ("a calm note gives a calm voice") is now confirmed by our model's own makers, with listeners [P].
- **Speed:** we ask for 190 words a minute or more, and `v18es` ran at 232. A Spanish university project on radio ads found about **180** best for attention and memory, with clear high-low contrast and only 5 to 10 stressed words per ad [R] [CORDIS](https://cordis.europa.eu/article/id/190888-prosody-strategies-to-improve-attention-and-memory-of-audio-messages). Radio, not TikTok, and the owner disliked slow speech; but **contrast may matter more than speed**.
- **Questions** (doc 88): weak in every free model in that table (47 to 53 % for dots.tts, VoxCPM2 and our copy mode) [P]. Writing fewer short questions is cheaper than fixing them.
