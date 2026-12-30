# Voice dials: how HeyGen does it, and how we can (30 December 2026)

Web research only. Nothing was run, downloaded or trained. Code was read, not changed.

**How each claim is marked**
- **[P]** I read it in the primary source (paper, official docs, code page, licence).
- **[V]** The seller's own claim or own test. Read at the source, but not independent.
- **[U]** User report or blog.
- **[S]** Seen only in a search summary. I did not read the page itself.
- **[O]** Our own earlier trial, with its document number.
- **[I]** My inference.

## 1. Short answer

1. **HeyGen's "excitement" dial is a small add-on to the voice model.** They trained it on pairs of recordings where the livelier, still faithful one was marked as better. The dial sets how strongly the add-on counts: 0 is the plain model, 1 is the full add-on. [V]
2. **Speed, pitch and melody are separate numbers.** The melody number is given to the model as an input. For speed and pitch the docs do not say whether the model or a later sound tool does it. [V]
3. **We already have the socket for such an add-on.** Our voice program accepts one with a strength setting. [P] **Nobody has published a fitting add-on.** I found none. [P, search on 30 December]
4. **What works today without training is the sample.** A lively real sample gives a lively copy. This has been shown on our very model family. [P, O]
5. **Build two dials: Energy and Speed. Add one button: "Say this line again".** Handle pauses, endings and stressed words automatically.
6. **Biggest doubt:** sound processing can make a voice quicker and more melodic. It cannot add the effort of a really excited voice. "Lively" may end up as "me, but faster".

## 2. What HeyGen offers today

### The controls
| Control | Range | Works on | Source |
|---|---|---|---|
| Expressiveness | 0 to 1 | quick clones, HeyGen's own engine only; professional clones reject it | [boost docs](https://developers.heygen.com/docs/voices/heygen-voice-expressiveness-boost), [speech docs](https://developers.heygen.com/docs/voices/heygen-voice-speech) [P] |
| Similarity | medium, high, extra high, max | quick clones; fixed when the clone is made | [similarity docs](https://developers.heygen.com/docs/voices/heygen-voice-similarity) [P] |
| Speed | 0.5 to 1.5 in videos; 0.75 to 1.25 in the speech service | videos: all engines | [video docs](https://www.heygen.com/docs/voice-in-avatar-videos), [speech reference](https://developers.heygen.com/docs/reference/generate-model-speech) [P] |
| Pitch | 4 half tones down to 4 up | HeyGen engine, professional clones too | same [P] |
| Melody ("inflection" or "pitch variance") | 0.5 to 2 times | HeyGen engine, professional clones too | same [P] |
| Volume | 0 to 1 | all engines | video docs [P] |
| Tags in the text | such as a pause or a mood | HeyGen engine; in the Studio, firms must ask for it | [Studio help](https://help.heygen.com/en/articles/16139180-advance-voice-settings) [P] |

- **Engines:** HeyGen's own, ElevenLabs, Fish, Cartesia and two older ones. The other engines get fewer dials: ElevenLabs has stability, Fish has stability and similarity, Cartesia has none beyond the common ones. [P, video docs]
- **Share of use:** HeyGen says its own engine has 42 %, ElevenLabs 40 %, Cartesia 7 %, Fish 3 %. [V, [26 October 2026](https://www.heygen.com/research/how-a-video-company-built-the-no-1-voice-model)]
- **Switched off on 18 December 2026:** describing the delivery in plain words, and copying the delivery of your own recording. Both belonged to an engine called Panda. [P, [help page](https://help.heygen.com/en/articles/11202248-using-voices-in-the-ai-studio)] Many guides still describe them, so older advice is out of date.
- I found no slider for stressing one word. [P, absence in the pages read]

### Why it works on a clone
From HeyGen's [technical report](https://dynamic.heygen.ai/www/research/introducing-heygen-voice/heygen-voice-scene-aware-voice-cloning-for-talking-videos.pdf) [V]:
- The training pairs were judged first by a machine, then by people. The machine compared each candidate with the person's recording, so drifting away from the person was not rewarded.
- The result is a small add-on (a LoRA, a thin layer of extra weights). The dial multiplies it.
- They run two kinds of clone. One adapts its delivery to the scene. The other stays as close to the recording as possible.

### Does the dial cost likeness?
**Yes, by their own account.**
- For the closest copy they advise similarity at maximum and expressiveness at **0**. For videos they prefer **0.5**. [P, boost docs]
- In their likeness ranking the "close" clone scores 1144 and the "adapting" clone 1000. For storytelling the order is reversed. [V, report]
- 43 volunteers scored videos of themselves: adapting clone 76.1, close clone 72.6, Cartesia 63.1, ElevenLabs v4 59.2. Some found the adapting clone less like them. [V, report]
- They publish no test of likeness at each dial position. A reseller's advice even differs: [Runware](https://runware.ai/docs/models/heygen-voice-1-0/guides/voice-cloning) calls 0.5 the closest. [V]

### What users say
Most reports are from before the present engine, or do not name the engine. I found no independent listening test of the new dial. Reddit could not be read.

| Date | Report | Source |
|---|---|---|
| February 2026 | One person, by ear: speed 0.98 sounded best, 1.0 rushed, 0.95 slow, 0.9 much too slow | [blog](https://blog.juchunko.com/en/heygen-voice-ab-test/) [U] |
| March 2026 | HeyGen and ElevenLabs clones both spoke faster than the person; HeyGen gave the wrong accent | [blog](https://www.aitoolssme.com/blogs/elevenlabs-heygen-ai-voice-cloning) [U] |
| March 2026 | Clone too fast or too slow however it was set; not close enough to the person | [review](https://webhostingcat.com/heygen-review/) [U] |
| Updated July 2026 | HeyGen kept accent and pitch better, but was flat on excited and hurt lines; ElevenLabs had more feeling | [comparison](https://gregpreece.com/articles/heygen-vs-elevenlabs-voice-cloning) [U] |

**HeyGen's own advice for a flat clone** is to record the sample with more energy than usual. [V, [blog, December 2026](https://www.heygen.com/blog/how-to-perfect-your-ai-voice-clone)] So even they lean on the sample.

## 3. The others, briefly

| Service | Dials | Catch on a person's own clone |
|---|---|---|
| ElevenLabs | stability, similarity, tags; speed and style on older models, **not on v4** ([settings](https://raw.githubusercontent.com/elevenlabs/skills/main/text-to-speech/references/voice-settings.md) [P]) | Tags work best if that mood is in the samples ([guide](https://elevenlabs.io/docs/best-practices/prompting/eleven-v3) [P]). One company's guide says a clone in v3 sounded like a stranger ([December 2026](https://inference.sh/blog/guides/elevenlabs-v3-voice-cloning-fix) [U]) |
| Cartesia | speed 0.6 to 1.5, volume, moods in test phase, English ([docs](https://docs.cartesia.ai/build-with-cartesia/sonic-3/volume-speed-emotion) [P]) | Moods work best on certain stock voices. Professional clones ignore speed and take the pace of the recordings |
| Hume Octave | speed 0.5 to 2; acting directions only on version 1 ([docs](https://dev.hume.ai/docs/text-to-speech-tts/acting-instructions) [P]) | Limits on clones are not stated |
| MiniMax | speed, volume, pitch, a list of moods ([docs](https://help.aliyun.com/en/model-studio/minimax-synchronous-speech-synthesis-api) [P]) | No clone test found |
| Fish | through HeyGen: stability, similarity | Own docs not checked |
| Captions | mood tags in the text ([help](https://captions.ai/help/mirage/step-1-script-and-audio/generate-audio) [P]) | The clone keeps the energy of the recording |
| Descript | one clone per speaking style ([help](https://help.descript.com/ai-speech/custom-speaker) [S]) | This is simply a bank of samples |

**Pattern [I]:** the whole field meets the same wall. More freedom in mood means less of the person. Nearly everybody falls back on "record a livelier sample".

## 4. Ways to steer a clone

| Way | What it is | Evidence | For us |
|---|---|---|---|
| **Lively real sample** | The copy takes over the mood of its sample | On Qwen3-TTS 1.7B: lively sample preferred 75.7 % against 19.2 %, 3,360 comparisons, 20 listeners ([Alibaba, November 2026](https://arxiv.org/abs/2611.19787) [P]). Ours: a real livelier sample gave a livelier voice [O] | **Best. Free, no extra memory** |
| **Trained add-on with strength** | HeyGen's way | Same paper: mood score 18.5 to 66.8 with 20,000 pairs and 500 voices. **Cost of all stages:** likeness by ear 4.00 to 3.80, by machine 0.72 to 0.59. Not released [P] | Socket exists. Needs training and the owner's yes |
| **Pushing the model inside: pace** | Adding a "faster" direction while it speaks | 36 listeners, 800 pairs: preferred 48.2 %, plain stretching 40.8 %, no difference 11 %. English only ([paper](https://arxiv.org/abs/2609.33810) [P]) | Hardly better than stretching. Needs changes in the program. Skip |
| **Pushing the voice print: mood** | Adding "lively minus flat" to the short summary of the voice | [Paper](https://arxiv.org/abs/2606.05367) on our model: works, machine scores only [P]. Ours: **no effect with the 30 s sample, a very strong one with the voice print only**, but the person was lost (likeness 0.67 at strength 1, 0.47 at 2.5, against 0.76) [O, 68]. That push came from strangers' acted voices. See the idea with the person's **own** push below |
| **Pushing the layers: mood** | The same, deeper in the model | A [Cantonese pack](https://huggingface.co/jmtl/hk-cantonese-cc0-qwen3-tts-emotion-steering) works for anger, fear and sadness by one listener's ear. Joy is untested by ear, surprise was not heard. Likeness by machine 0.68 to 0.70, against 0.84 between two normal takes [P] | Needs changes in the program. Not ready |
| **Pushing inside: vocal effort** | Speaking up, as in noise | Likeness held, Spanish too. Only 7 listeners, and the question was being understood in noise ([paper](https://arxiv.org/abs/2610.07647) [P]) | Watch. It targets what sound tools cannot do |
| **Instructions in words** | "Say it excitedly" | Our clone model does not take them ([Qwen](https://github.com/QwenLM/Qwen3-TTS) [P]) | Not available |
| **Finishing the sound** | Changing pace, pauses, melody afterwards | Mixed, see part 5 | Cheap, small range |

**One useful detail.** The mood paper swapped parts of the sample. The mood followed the *voice print* (the short summary of a voice), not the sample's sound codes. [P] Our light voice uses only the voice print. So an excited sample may also work on weak laptops. [I, untested by ear]

**An untried idea that follows [I].** Take the push from the person's own recordings: their liveliest minus their calmest. Add it to their voice print with a strength from 0 upwards. That would be a true dial without training, 4 KB in size, with no stranger's voice in it. Our light voice should accept it, because it uses the voice print only. I found no record that we tried this. The risk: a few recordings also differ in room and microphone, and the push would carry that along.

## 5. Dial by dial

### Speed
- **Our model has no speed setting.** It is an open complaint: [issue 239](https://github.com/QwenLM/Qwen3-TTS/issues/239), [issue 290](https://github.com/QwenLM/Qwen3-TTS/issues/290). [P] Slowing the sample by 20 % did not help one user. [U]
- **A likely cause** is described in [proposal 362](https://github.com/QwenLM/Qwen3-TTS/pull/362): text is fed in alongside the sample, so a long sample makes the model hurry. A 13 s sample drifted 17 % faster, a 4 s sample 2 % slower. [P, one contributor's numbers]
- **We saw the same direction.** Our copy speaks about 1.22 to 1.25 times faster than the owner. With the voice print only it was 1.10 times. [O, 64]
- **Stretching the finished sound works for small steps.** Making speech faster is easier than slowing it. Low male voices suffer most. ([test set](https://arxiv.org/abs/2006.00848) [P])
- **How far before it is heard?** I found **no** listening data for 1.1 to 1.2 times. Our own: 1.2 on a light Spanish take sounded wrong [O, 103]. Slowing to 0.87 sounded tame [O, 79].
- **My safe range: 0.93 to 1.10.** [I] One user heard steps of 2 to 5 %, so small steps are enough.
- **Pauses first.** Shortening pauses speeds up a line without touching a single word.

| Tool | Licence | Fit |
|---|---|---|
| ffmpeg `atempo` (used now) | LGPL, if built without GPL parts ([legal page](https://ffmpeg.org/legal.html) [P]) | Good enough to start |
| [Signalsmith Stretch](https://github.com/Signalsmith-Audio/signalsmith-stretch) | MIT [P] | Its maker advises 0.75 to 1.5 times [V]. Worth one comparison |
| [sonic](https://github.com/waywardgeek/sonic) | Apache 2.0 [P] | Small, made for speech |
| [Rubber Band](https://github.com/breakfastquay/rubberband) | GPL 2.0 [P] | Avoid in the app |

### Excitement
**What makes speech sound lively?** Studies agree on pace, short pauses and frequent stresses. They disagree on melody.

| Study | Result |
|---|---|
| [Berger and Niebuhr 2017](https://pub.dega-akustik.de/DAGA_2017/data/articles/000256.pdf), 2 speakers, 16 listeners [P] | Melody 1.5 times wider: more convincing. Narrower or slower: clearly worse. Higher voice: less attractive |
| [Berger 2024](https://macau.uni-kiel.de/servlets/MCRFileNodeServlet/macau_derivate_00006497/Berger_2024_Dissertation_final.pdf), 10 YouTubers [P] | Melody 1.5 times wider: **not** more enthusiastic; the original won. Faster speech: more enthusiastic. Very short pauses: more charismatic but less likeable |

- The YouTubers already had a very wide melody (about 18 half tones). The author suspects a ceiling there. Our lines are far below it: about 7.5 on average, against 7 to 13 in the owner's real speech over 5 s. [O, 79] So widening may still help us. [I]
- **Trial 25 widened finished takes by 1.3.** Words 29 of 32, likeness 0.831 against 0.834. It passed. **Nobody has listened to it yet.** [O, 67]
- **Safe amounts [I]:** melody up to 1.25 times, never wider than the person's own liveliest speech. **Never raise the voice as a whole.** The rejected happy voice was 5 to 9 half tones too high. [O, 79]
- **Loudness** is evened out at the end of our videos anyway. Only the difference between stressed and unstressed words survives.
- **Tools:** [WORLD](https://github.com/mmorise/World) has a free BSD-type licence. [P] [Parselmouth](https://github.com/YannickJadoul/Parselmouth) (Praat), which we use now, is GPL 3. [P] It is fine for tests; replace it before the app ships. WORLD rebuilds the whole voice and often scores below the Praat-type method in sound quality. [S]

**Could "match the person's own lively recording" be a calm, normal, excited dial?** As a *limit* for safety: yes. As the *engine* of excitement: unproven. I found no study that did this on clones and asked the person. Our own trials warn that better numbers did not mean a better voice. [O, 79, 97]

### Stress on one word
- Fixed boosts (higher, louder, longer) mostly just sound louder. They sound natural only in some sentences. ([October 2026](https://arxiv.org/abs/2610.39427) [P])
- Our own lift by hand gave a small gain in numbers. [O, 85]
- **Better:** more takes and a better sentence. Only 22 % of the variation came from the sentence; the rest was luck between takes. [O, 85] Put the key word last or in a short sentence. [I]

### Pauses
- **Already built today:** pauses over 0.6 s become 0.5 s. The owner has not judged it yet. [O, 103]
- Do not cut below about 0.2 s: likeability fell in Berger 2024. [P, trend only] Keep breaths. [I]
- No dial needed.

### Ending
- **Already built:** takes that stay high at the end are left out. Keep it automatic.
- Do not bend the melody down by hand unless every take fails. [I]

## 6. What we already have and do not use

Installed: audio.cpp 0.9.8 with Qwen3-TTS. Sources: [model options](https://raw.githubusercontent.com/0xShug0/audio.cpp/main/docs/models/qwen3_tts.md) and the project's release notes. [P]

| Feature | Use |
|---|---|
| **Add-on file with strength** (`qwen3_tts.lora`, `qwen3_tts.lora_scale`) | HeyGen's exact mechanism. Set once per start of the program, so lines of one energy level must be made together |
| **Text feeding** (`text_conditioning_mode`), new in 0.9.9 | Works with the voice print only, so only with our light voice. May calm the hurry |
| **Copying fix in 0.9.9** (21 December) | The voice print now matches the original program. Matters most for samples not at 24 kHz. Ours should be 24 kHz, so expect little |
| **Voice print with an own push** | Our trial script for this exists (`harness/eval/voice_emote.py`). It works only without the long sample |
| Randomness settings | Bolder did not help [O, 67] |
| Speed for this model | Does not exist |

**Qwen itself:** the public models are still those of January 2026. A model for cloning *with* instructions was announced by a contributor in [issue 14](https://github.com/QwenLM/Qwen3-TTS/issues/14). It is not out. [P] **If it comes, test it first.**

## 7. Newer open models

**Verdict: none is worth a switch for its dials.** I found no independent listening test showing that a dial on a clone keeps the person, for any model that fits.

| Model | Dial | Why not |
|---|---|---|
| CosyVoice3 | speed, moods | Apache 2.0. Its happy voice was rejected [O, 79] |
| ZONOS3-Mini | pace, moods | Apache 2.0. Already rejected |
| ZONOS3-Small | the same | 39 to 68 GB |
| VoXtream3 | words per second | Licence forbids commercial use; Latin American Spanish |
| OmniVoice | speed | Licence forbids commercial use since July 2026 |
| MOSS-TTS 1.5 | length | About 9 GB; English and Chinese |
| Chatterbox | "exaggeration" | MIT, has Spanish. Lively melody but low energy in our use [O, 79] |
| VoxCPM2 | style in words | Apache 2.0. The owner ranked it below the present voice |
| FireRedTTS3 | clone plus instruction | Apache 2.0. **Size and quality not checked** |
| Fish, Higgs, Breeze | various | Licences forbid commercial use |

Licences come from the model pages and [audio.cpp's list](https://raw.githubusercontent.com/0xShug0/audio.cpp/main/docs/model_licenses.md). [P] Check again before any use. An open licence on the weights does not prove that the training data were free.

## 8. (a) The dials to build

**Let the person hear the voice before the face is drawn.** Without a graphics card the voice took about 8 minutes and the mouth about 68. [O, 103] Changing the voice early is cheap. Changing it late is not.

| Control | What the person sees | What happens underneath |
|---|---|---|
| **Energy** | Calm, Normal, Lively | **Calm:** present sample, the take with middling melody. **Normal:** as today. **Lively:** the person's excited voice note if there is one, more takes for the opening, liveliest faithful take. Added only if they pass: the person's own push (experiment 2), melody up to 1.25 times wider (experiment 3) |
| **Speed** | Slower, Normal, Faster | 0.93, 1.0, 1.10. "Faster" shortens pauses first, then stretches. Never above 240 words a minute |
| **"Say this line again"** | A button per line, or a sentence to the AI chat | New takes for that line only; the last one is not offered again |

- All three run in the voice step or after it. No second model in memory.
- Every changed line goes through today's checks again: words, likeness, pitch, ending.
- In the chat, "more excited" sets Energy. "Slower" sets Speed. The person need not know that dials exist.
- **Offer the voice note, do not demand it:** about 15 seconds on the phone, as if telling a friend great news. Without one, "Lively" must be described honestly as a small change.

### Trying to refute this
**Strongest argument against:** the Energy dial may be a placebo.
1. In the best-matching study, wider melody did not make YouTubers sound more enthusiastic. [P]
2. In our own trials, energy and melody scores rose while the owner liked the result less. [O]
3. Real excitement includes vocal effort, a brighter and tenser sound. Stretching cannot make that. [I]
4. The model already speaks faster than the person. More speed may move it further from them. [O, I]
5. The proven part, a real excited sample, asks the person for one more recording. That goes against "one clip, nothing extra". Many people also freeze when told to sound excited. [I]

**What survives:** the sample route has solid evidence on this model, and it answers points 1 to 3. Points 4 and 5 remain. **So: if experiment 1 fails, or the owner does not want voice notes, and experiments 2 and 3 also fail, do not ship an Energy dial.** Ship Speed and "Say this line again" only.

## 9. (b) Experiments, best value for effort first

**Common rules, fixed now.**
- Numbers on 10 lines with 3 random starts, so 30 takes per arm. Same lines, same starts, one change.
- **Number gate:** at most 2 fewer takes with all words right; mean likeness at most 0.05 lower; middle pitch within 15 % of the person's own.
- **Ear:** 3 blind pairs, equal loudness, at most 30 s in total. The first take that passes the checks is used, not the prettiest.
- **Ear gate, unless stated otherwise:** the new one is livelier in all 3 pairs and none is "not me". All 3 by luck happens once in 8. That is weak, so a pass still needs a finished video.

| # | One change | Extra pass rule | Compute and memory | Licence |
|---|---|---|---|---|
| **1** | **Sample:** a real excited voice note of about 15 s instead of the present sample, which is cut to the same length (length alone changes the pace). Needs the owner's yes and one minute | No words a minute above 240 | One normal voice run, about 5 GB, nothing new. If it passes, repeat with the light voice | No new parts |
| **2** | **Own push:** light voice, voice print plus "own liveliest minus own calmest" at strength 1.0, against strength 0. Existing recordings only | Middle pitch gate is decisive: earlier pushes raised the voice. One strength, fixed now; others only in a new trial | One voice run per arm, about 4.5 GB as now, plus 4 KB | No new parts. Own recordings only |
| **3** | **Finish:** melody of finished takes 1.25 times wider, middle pitch unchanged | Not wider than the person's liveliest real 5 s | Seconds on the processor; well under 1 GB [I]; after the voice step | Test with Praat (GPL, not shipped). App: WORLD (BSD type) or own code |
| **4** | **Speed:** finished takes at 1.10 with Signalsmith Stretch | Ear gate is different: in all 3 pairs the faster one is "fine" or better | Seconds; well under 1 GB [I] | MIT |
| **5** | **Trained add-on** at strength 0.5 against 0. **Needs the owner's yes: this is training** | Trained and tested on different people; at least 4 test voices pass the number gate | Days of work; may not fit in 8 GB; perhaps free cloud credit. In the app: a small file | Only data that allow commercial use. No output of services that forbid training |

**If the owner declines the voice note, start with number 2.** Numbers 2 to 4 need nothing from them but 30 seconds of listening each.

**Upkeep, not an experiment:** try audio.cpp 0.9.9 when convenient. Run today's word, likeness and pace checks on the old and the new version, and keep the old one if any is worse.

**An idea for number 5 [I].** Take speakers with both a flat and a lively recording. Let the present model speak each line twice, once from each. Teach the add-on to prefer the lively result *while it is shown the flat sample*. The voice is the same person on both sides, so the lesson is "livelier", not "someone else". Alibaba's likeness loss shows the risk. Finding enough speakers with a clean licence is the hard part: well-known emotion sets are for research only (from memory; check each).

## 10. (c) What not to do

- **Do not repeat:** the happy CosyVoice voice, the ZONOS3 melody dial, strangers' mood directions added to Qwen3-TTS, samples made by another model, acted takes converted into the voice, IndexTTS.
- **Do not raise the pitch** to sound excited.
- **Do not trust a mood score.** It may reject a take, never choose the winner.
- **Do not stretch beyond 1.10** until the ear has agreed.
- **Do not build the pace trick inside the model.** It barely beats plain stretching.
- **Do not offer HeyGen's full panel.** Similarity, pitch, melody and stability mean nothing to a 50-year-old alone.
- **Do not add a word-stress slider.** Rewrite the sentence or take it again.
- **Do not ship Praat or Rubber Band** inside the app without a decision on their GPL licence.
- **Do not promise "like HeyGen".** We have their socket, not their training.

## 11. What I could not verify

- Whether HeyGen's speed and pitch are done by the model or afterwards.
- How much likeness HeyGen loses at each dial position. All their numbers are their own.
- Who made the Panda engine.
- Reddit threads, and user reports about the new engine from November and December 2026.
- Fish's own control docs; Hume and MiniMax on clones.
- Any listening test of 1.1 to 1.2 times speed, or of Signalsmith or Rubber Band on speech.
- FireRedTTS3: size, memory, quality.
- Whether the person's own push (experiment 2) works at all. It is my idea, not a finding.
- Whether an excited sample keeps its mood through the voice print alone, by ear.
- ElevenLabs' speed range: one official page says 0.7 to 1.2, another 0.25 to 4. HeyGen's two services also differ (see part 2).

## 12. Trial 48 = experiment 2, rule written before the run (30 December)

- Chosen first because it asks nothing of the owner: they do not want extra filming, and a real excited voice note stays an offer.
- Script `harness/eval/voice_push.py`. Light voice, English, sample `me_lively`. Push: 5 s pieces of two real recordings, liveliest third minus calmest third by pitch span, inside each recording, then averaged. Strength 1.0 against 0. 10 opening lines x 3 starts, 30 takes per arm, same lines and starts.
- **Number gate:** at most 2 fewer takes with all words right; mean likeness at most 0.05 lower; middle pitch within 15 % of the sample.
- **Ear gate:** 3 blind pairs, at most 30 s, the first take per line that passes the checks: livelier in all 3 and none "not me".
- If the push hardly changes anything (span and pace within the spread between starts), that is a "no", not a reason to turn it up in the same trial.
- Known weakness, fixed now: two recordings, few pieces. If the two recordings disagree on the direction (cosine under 0.2), the push is mostly noise and I say so.

## 13. Trial 49 = experiment 1, rule written before the run (30 December)

- The owner proposed asking each person for one recording per mood when their voice is set up, and sent an excited one (17.8 s, 16.6 s used). Trial 48 waits.
- One change: the sample. The app's normal voice (6-bit model, sample read in full), `me_excited` against `me_lively` (17.4 s, the sample of the last videos). Not cut to equal length: 5 % apart.
- 10 opening lines x 3 starts = 30 takes per arm, `harness/eval/voice_mood.py`.
- **Number gate:** at most 2 fewer takes with all words right; mean likeness at most 0.05 lower; middle pitch within 15 % of the excited sample's own; mean pace at most 240 words a minute.
- **Ear gate:** 3 blind pairs, at most 30 s, first take that passes in each arm: the excited one livelier in all 3, none "not me". One listener, 3 pairs: a pass still needs a finished video.
- Known before the run: by the pitch measure the excited recording is higher (126 against 115 Hz) but not wider (7.3 against 13.2). So the numbers may well say "no livelier"; the ear decides.

**Result.**Trial 49, a real excited recording (17 s) as the sample instead of the lively one, 30 takes each. The owner, after the blind clip: "this sounds excited, and it sounds like my voice", and that the real issue had been the material: the right emotion was never recorded. They named no letters, so the pair by pair rule is NOT answered. Numbers: words right 21 of 30 against 23; middle pitch 128 against 111 Hz; pace 194 against 196 words a minute; pitch span the same (6.1, 6.2). The likeness score fell from 0.81 to 0.62, which FAILS the rule written before (at most 0.05 lower); the check compares every take with one calm recording of the person, so it is a bad judge of another mood. Built: `opening_sample` in the story, used for the opening line only and compared with itself. A finished video follows.
- 2026-12-30: Why the excited takes scored low on likeness: the yardstick, not the voice. 10 takes per arm against four recordings of the person: excited takes 0.79 against the excited recording and 0.59 to 0.63 against the calm ones; lively takes 0.77 to 0.80 against the calm ones and 0.57 against the excited one. So each copy is as close to its own recording as the other is. Found after the run, so it explains the failed number rule but does not turn it into a pass. The app now compares an excited line with the excited recording.
- 2026-12-30: The mall video with the excited opening line: the owner's mother and brother "said it's my voice, and it sounded good excited"; the owner: "some weird intonations but highkey super strong already so i'm not worried". Three listeners who know the person, one video, not blind, and the question whether the step from the first to the second line sounds natural was not answered in so many words. The app now uses a person's excited recording for the opening line by itself when they have given one (English only so far). Open: odd intonations here and there.
