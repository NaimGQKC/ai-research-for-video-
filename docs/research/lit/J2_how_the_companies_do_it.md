# J2. How the companies get good talking-head video, and what we can borrow

Written 2026-12-24. Research only. No GPU job was run, nothing was installed.

**Tags.** [read page] = I opened the source. [snippet] = only seen in search results. [our data] = checked on our own files. [inference] = my reasoning. Vendor numbers are the vendor's own unless stated.

## 0. Short answer

1. **Best-of-N (make several, keep the best) is real, but the documented product use is early and cheap.** Synthesia makes several *motion* candidates, scores them, and only then renders one. I found no company documenting best-of-N on finished lip-sync, and no paper testing it with human judges.
2. **It removes rare disasters better than it raises average quality.** That is the clearest result in speech generation. Our problem (sudden flickers) is of that kind, but only if the flicker depends on the random start. **We do not know that yet. It is the first thing to test.**
3. **No automatic score is proven to pick the best of several versions from the same model.** The usual sync score agrees with people on 72 % of pairs, and prefers exaggerated lips.
4. **The companies avoid much of the problem before generating:** strict filming rules, automatic rejection of bad footage, big models that see 6 s or a whole shot at once (ours sees 0.64 s), and re-making only the part that changed.
5. **A December 2026 paper reports our exact complaints on our exact model** (LatentSync 1.6: flicker, twitch, seams every 0.64 s). It blames the twitch mostly on shaky face alignment. Our installed code has the same shake. But my check on our clips suggests it explains little of *our* visible faults (section 3).
6. **Show the face less: reasonable, but weakly proven.** Good evidence on face share and watch time in short videos does not seem to exist.

## 1. Best-of-N

### Who does it
| Who | What | Gain reported | Source |
|---|---|---|---|
| Synthesia Express-2 | Several motion candidates from the audio; an audio-to-motion matching model picks one; the expensive renderer runs once. Number of candidates not stated. | None stated | [read page](https://synthesiaresearch.github.io/express-video) |
| HeyGen | Not documented for generation. Uses reward models and human raters in *training*, including filtering out bad cases (identity drift, deformed teeth, odd blinking). Tells users to film takes 2 to 3 times and keep the best. | - | [read page](https://www.heygen.com/research/avatar-v-data), [filming guide](https://help.heygen.com/en/articles/18966997-create-your-best-digital-twin-avatar-6-filming-guide-tips) |
| CachedSearch (paper) | Cheap drafts, score them, re-make only the winner at full quality | Best of 8 keeps 94.7 % of the gain at 63 % of the cost. **With 2 versions nothing is saved.** Draft and full version agree on the winner 72 % of the time; much weaker on other models | [read page](https://arxiv.org/abs/2607.23159) |
| Video-T1 (paper) | Best-of-N for text-to-video | Total score 81.6 to 84.4, mostly "does it match the text". Gains for smoothness and flicker less clear | [read page](https://arxiv.org/abs/2503.18942) |
| LatSearch (paper) | Scores half-finished videos and drops bad ones | Up to 79 % less time than other searches | [snippet](https://arxiv.org/abs/2603.14526) |
| Speech, self-check by speech recognition | Make N, transcribe, keep the most correct | No complete failures seen from N=2 on normal text, N=4 on hard text | [read page](https://arxiv.org/abs/2606.18323) |
| Speech, choice of checker | Same idea | Word error only 2.06 to 1.72 % at N=10; the "best" checker depends on which related model does the judging | [read page](https://arxiv.org/abs/2607.08256) |

Lip-sync: several searches found no test-time best-of-N with a human check. "Not found" is not proof that none exists.

### Which automatic scores agree with people
| Score | Agreement | Warning |
|---|---|---|
| Sync-C (the usual sync score) | 72.3 % of pairs on lip-sync | Likes exaggerated lips |
| Picture-quality score | 68.9 % of pairs on visual quality | |
| Amount of movement | 78.4 % of pairs on motion | |
| General video-language model | 53 to 63 % of pairs | Near a coin toss |
| Trained critic (Talking-Critic) | 87 to 95 % | Needs a big model |
| PVSync | Per 0.48 s piece: finds 70 % of bad pieces with 16 % false alarms (one human rater finds 59 %) | Code only promised |
| Mouth sharpness (MUSIQ) | 0.77, comparing whole systems | Not tested between versions of one model |

Sources: [Talking-Critic](https://arxiv.org/abs/2508.11255) [read page], [PVSync](https://arxiv.org/abs/2610.09223) [read page], THEval (see `D8`).

- The [NTIRE 2025 contest](https://arxiv.org/abs/2506.02875) [read page] reached 0.80 correlation, but across *different* generators.
- The LatentSync paper in section 3 shows that automatic lip readers hardly react to twitch, flicker or a smudged mouth. **Do not use lip-reading or sync scores to find our faults.**
- A score that only punishes flicker will choose still, closed mouths [inference; CachedSearch also saw that its shortcut reduces movement].

### Per clip or per piece, and how to join
- Per piece is better for long clips: one bad moment should not throw away 40 good seconds [inference].
- HeyGen joins 6.4 s pieces by giving each new piece the last frames of the previous one, a 2-frame overlap, and one fixed appearance example for the whole video [[read page](https://www.heygen.com/research/avatar-v-inference)].
- LatentSync users see seams when pieces are simply glued; one suggests at least 4 frames of overlap [[read page](https://github.com/bytedance/LatentSync/issues/326)].
- Our case is easier: outside the mouth area the picture is always the real video. So a join only shows in the mouth. Switch in a pause, at the frame where both versions look most alike, or under a cutaway [inference].

### Design that fits 5 to 6.5 minutes per 3 s
**Do not make N versions of everything. Make one, check it, re-make only flagged pieces (at most 2 retries).**

Illustration for 45 s of face (15 pieces, 6.5 min each with moving borders). It *assumes* 30 % bad pieces, a perfect checker, and faults that are pure luck:

| Plan | Time | Bad pieces left |
|---|---|---|
| One version | 1.6 h | 4.5 |
| 3 versions of everything | 4.9 h | 0.4 |
| Re-make only flagged, max 2 retries | 2.3 h | 0.4 |
| Same, face on screen half the time | 1.1 h | 0.2 |

1. Checker: biggest frame-to-frame jump, plus sharpness drop, plus a guard that the mouth still opens enough. Sync score only as a minimum.
2. If all three tries fail, put a cutaway over that moment.
3. Offer the user two versions only for the first 3 seconds, not for the whole clip.
4. When testing: compare *picked* against *random* against *worst* version, by eye. Never report the picking score as proof.

**Main risk.** Our ghost lips (P31) stayed with another random start and went away with another setting. If flickers behave like that, best-of-N is useless and settings are the answer.

## 2. What each company does

### HeyGen
**Documented by them**
- Avatar V: pieces of 161 frames (about 6.4 s), 24 passes, 8 GPUs per request, a last step that sharpens the mouth. It skips frames without a visible face. [[inference page](https://www.heygen.com/research/avatar-v-inference), [report](https://arxiv.org/abs/2606.13872)] [read page]
- Older system: main pieces plus "bridge" pieces made between two neighbours, so errors do not add up. [[read page](https://www.heygen.com/research/avatar-inference-at-scale)]
- Avatar 6 (Nov 2026): claims no length limit and 10 passes; **does not explain how drift is avoided**. Changing a word re-makes only the affected part (34 % of frames in their example). Own test: side by side, people took it for the real one 42 % of the time (50 % would be perfect). [[read page](https://www.heygen.com/research/avatar-6-model)]
- Filming: one take of 1 to 2 minutes, tripod, waist up, soft front light, hands off the face. They warn that a small face gives softer lips and teeth. [[guide](https://help.heygen.com/en/articles/18966997-create-your-best-digital-twin-avatar-6-filming-guide-tips)] [read page]
- Automatic rejection: no face, no sound, wrong length, lost face tracking from too much movement, large head angle, low resolution. [[error codes](https://help.heygen.com/en/articles/9824740-video-avatar-creation-error-codes)] [read page]

**Reported by others.** An API reseller got 48 s of video in 293 s for $5.08; gestures drifted from the instructions. [[read page](https://blog.segmind.com/heygen-avatar-6-guide-real-api-tests-costs-and-gotchas/)] Credits lost on failed videos: anecdotes only (see `E1`).

**Not found.** Automatic retries or a quality check on finished videos.

### Synthesia
- Documented: motion selection (section 1); user controls for another take and for intensity; about 8 minutes of computing per minute of video. [[read page](https://synthesiaresearch.github.io/express-video)]
- Footage: one take of 1 to 5 minutes, both eyes and the mouth visible, no overacting because it causes distortions. The user confirms the rules and can re-record. [[read page](https://help.synthesia.io/en/articles/9738995-how-can-i-create-a-great-personal-avatar)]

### Sync Labs (closest to our task)
- They say earlier models worked on small separate snippets, and sync-3 handles a whole shot at once. [[read page](https://sync.so/docs/models/sync-3)]
- Long videos are still cut in 30 to 40 s pieces. **Quality can drop when a cut falls where the face moves fast or is partly hidden.** Advice: stay under 2 minutes, stabilise, 1080p. [[quality tips](https://sync.so/docs/compatibility-and-tips/improving-lip-sync-quality.md), [footage tips](https://sync.so/docs/compatibility-and-tips/media-content-tips.md)] [read page]
- The older model needs natural speaking movement in the source; sync-3 can open closed lips. That is the same weakness we fought in P39 and P40.

### Captions (Mirage)
- Documented: their "Prompt to Video" mixes a talking avatar with cutaway pictures, zooms, cuts, music and transitions, added automatically. [[read page](https://captions.ai/help/docs/project/mirage-edit.md)] **This is the closest product to the "show the face less" idea.**
- Not found: length limits, drift handling, quality checks.

### Higgsfield
- Mostly a shop window for other companies' models (Kling, Wan, InfiniteTalk, Sync). Its blog says most models stop at 10 to 15 s, so longer videos are made in parts and joined. Its own pages disagree on the number of models. [snippet: [blog](https://higgsfield.ai/blog/make-ai-lipsync-videos)]
- Lesson: letting people compare models on the same shot is the product [inference].

### Hedra and D-ID
Weak evidence. Hedra: sources disagree on maximum length [snippet]. D-ID: at least 1 minute of footage with the face always visible [snippet]. I could not open good technical pages for either.

### What they share
| Problem | What they do | Can we copy it? |
|---|---|---|
| Drift between pieces | Longer pieces, frames carried over, one fixed example | Partly: moving borders (P41), one example set |
| Teeth | Big models, extra sharpening step, teeth visible in the example | Partly: open-mouth example (P40) |
| Fast movement | Reject or warn | Yes, free |
| Bad moments | Re-make a part; let the user retry | Yes |
| Speed | 8 large GPUs, models trained for few passes | No |

## 3. Finding and repairing only the bad moments

### The paper about our exact model
[arXiv 2612.05183](https://arxiv.org/abs/2612.05183), Dec 2026 [read page]. One computer-made character, one viewer who was not blind, no human study. They retrained the model; the fixes below need no training.

| Complaint | Cause they found | Fix | Effect |
|---|---|---|---|
| Twitch in jaw and cheeks | Face alignment points are rounded and hardly smoothed; they shake by 1.9 to 2.5 pixels | Smooth over time, no second rounding | Shake 0.15 to 0.23 pixels; mouth flicker 2.08 to 1.50 |
| Seam every 0.64 s | Separate 16-frame blocks | Overlap by half and average | Flicker at block starts 2.77 to 2.12, at about twice the cost (measured together with a frame-rate change) |
| 5 Hz stutter | 30 to 25 fps by dropping frames | Native 25 fps | Unevenness 1.35 to 1.12 |

**Is it true for us?** [our data, CPU, existing P40 files]
- Yes, the cause is there. The installed code rounds twice, smooths only one small term, and stores the alignment in half precision, which rounds its position part to whole pixels at typical sizes. Over our 30 clips the mouth position shakes by 2.1 pixels per frame on average; smoothing would leave 0.4.
- **But it is probably not our main fault.** On 12 clips, the generated skin followed about 93 % of the shake, so it mostly cancels when pasted back. Only 10 % of each clip's three biggest jumps fall on the 10 % shakiest steps, which is pure chance.
- Limits: I could only track skin around the lips, not the lips. Our jump measure subtracts the real face's change in the same shaking crop, so it may hide some of this. The paper pastes the whole face; we paste only a mask.
- Conclusion: a cheap fix worth one small test, not the cure. `D2` already suggested it.

**Also check:** phone video is often 30 fps. Dropping frames to reach 25 may add stutter.

### Other work
- [ArtiFix](https://arxiv.org/abs/2611.40165) (Nov 2026) [read page]: one model marks the broken area, another redraws only that area using the frames around it. Viewers preferred this to making the video again. Needs training and large GPUs. I did not find a code link in the text.
- [DVAR](https://arxiv.org/abs/2601.20297) [read page, partly]: looks for movement peaks first, then inspects only those frames. This supports our simple jump measure as a first filter.
- I found no paper that detects flicker in lip-sync output and re-makes only those frames. One extended search; do not claim it as new without a proper check.

### Repair we could try [inference]
Re-make only the 16 frames around the fault, with a new random start, while holding the good frames on both sides fixed at every pass. Holding known parts fixed is an old trick ([RePaint](https://arxiv.org/abs/2201.09865)). About 1 minute per repair instead of 5 to 6.5.

## 4. Faster on 8 GB

**Where our time goes** [our data]: about 83 % is the main network. Decoding pictures is about 5 %. So a small decoder cannot help much, and TAESD's own notes mention lost detail and flicker [[snippet](https://github.com/madebyollin/taesd)].

| Method | Evidence | Verdict |
|---|---|---|
| Reuse work between passes (DeepCache) | Built into LatentSync, **not used in our wrapper**. On a similar portrait model: 1.9 times faster, sync 5.75 to 5.86, but the video-smoothness error rose from 116 to 165 ([read page](https://arxiv.org/abs/2509.00052)) | Test, with flicker as the judge |
| 10 passes with a better solver (DPM-Solver++) | One user: about 40 % faster and practically the same result, no numbers ([issue 290](https://github.com/bytedance/LatentSync/issues/290)) [read page] | Test |
| 8 to 12 passes | Another user: close to 20; at 4 it drifts ([issue 365](https://github.com/bytedance/LatentSync/issues/365)) [read page] | Same test |
| Compiled network (TensorRT) | 32.5 % faster on a newer 16 GB card (same issue) | Later; not shown on our card |
| Skip repeated picture encoding, better batching | 1.39 times on a data-centre card ([read page](https://arxiv.org/abs/2612.11119)) | Small for us: encoding is about 5 % |
| SyncCache | 3.3 times, sync unchanged ([read page](https://arxiv.org/abs/2606.30849)) | Other model type |
| 8-bit or 4-bit weights | Speed gains need newer cards; for us it saves memory only | No |
| Moving borders instead of overlap | In the Sonic paper: 17.0 against 22.5 run time, with slightly better sync and smoothness ([read page](https://arxiv.org/abs/2411.16331)) | Supports the P41 choice |

Reusing work between passes clashes with moving borders, because stored results belong to the old blocks. Move the borders only on passes that are computed in full [inference].

## 5. Social-video facts

**No solid study found for:** how long a talking face can stay before a cut, the best share of face time, or the effect of cutaways on watch time in Reels or TikTok. "Cut every 1.5 to 3 seconds" comes from tool vendors' blogs.

| Question | Best evidence | Strength |
|---|---|---|
| How often do videos cut? | 1,200 Reels on social issues: 0.24 shots per second on average, roughly one per 4 s, with a very wide spread ([read page](https://arxiv.org/abs/2604.19995)) | Medium; describes, does not prove what works |
| How much face? | Same set: face time averages 0.27 on a 0 to 1 scale. I read that as about 27 % of the time | Medium; my reading |
| More cuts, more engagement? | Medium stimulation gets the most likes and comments; too much gets fewer. Confirmed on 14,492 other videos. A TikTok shop study also found a middle number of shots best ([snippet](https://www.emerald.com/intr/article-abstract/doi/10.1108/INTR-07-2023-0521/1255369/Exploring-user-engagement-behavior-with-short-form)) | Medium; correlation, not watch time |
| Is a plain talking head normal? | Yes: about two thirds of 398 mental-health TikToks ([read page](https://pmc.ncbi.nlm.nih.gov/articles/PMC12021991/)) | Medium; one topic, 2022 to 2023 |
| Does hiding the face part of the time hurt? | Online course, 12,468 learners: no overall difference in learning or drop-out, but more mental effort with the part-time face ([read page](https://vhil.stanford.edu/publications/learning/instructors-face-video-instruction-evidence-two-large-scale-field-studies)) | Strong study, other setting |
| Captions | Facebook, 2016: +12 % view time on video ads, own data, repeated by the press [[snippet](https://www.3playmedia.com/blog/captions-increase-viewership-for-facebook-video-ads/)]. Text on screen in 67 % of viral and 30 % of other TikToks, 400 videos ([snippet](https://arxiv.org/abs/2111.02452)) | Weak to medium |
| Close-ups | Only 1 % of viral TikToks used wide shots, against 17 % of others (same 400) | Weak |
| Opening | Instagram now reports how many people leave in the first 3 s ([snippet](https://metricool.com/instagram-reel-analytics/)). No trustworthy target number found | Weak |
| Length | Buffer, 1.1 million TikToks: over 60 s gets more reach and watch time ([snippet](https://buffer.com/resources/longer-tiktoks-get-more-views-data/)) | Weak; better creators may make longer videos |

**Reasonable starting format** [inference]: face for the first 2 to 4 s, then a mix with 30 to 50 % face, one change of picture about every 4 s, captions always, face again at the end. This also cuts generation time by half or more.

## 6. How MoneyPrinterTurbo works

Read: [README](https://github.com/harry0703/MoneyPrinterTurbo), licence and code, December 2026 [read page].

1. **Script:** a language model writes it from a topic, or you supply it.
2. **Voice:** Edge TTS by default (free, online), many paid ones, or **your own audio file**.
3. **Search words:** the language model gives about 5 English search terms of 1 to 3 words for the whole script.
4. **Pictures:** searches Pexels (default), Pixabay or Coverr, or uses your files. It filters by shape and length. **In the default path I saw no check that the clip really shows what is being said.**
5. **Order:** random by default, at most 5 s per clip. An option follows the script order; it is **off** by default.
6. **Captions:** from the voice's own timing (fast), or Whisper on your computer. With your own audio you need Whisper.
7. **Joining:** cuts clips to the length of the voice, then adds captions and music.

**No talking face anywhere.** We would borrow the cutaway and caption half.

**Licence:** MIT, so reuse and selling are allowed if the notice is kept. The bundled music comes partly from YouTube and the README itself warns about copyright: **do not use it.**

| Source | Allowed | Not allowed or required |
|---|---|---|
| [Pexels](https://www.pexels.com/license/) | Free use and editing, no credit needed | People shown in a bad light, implied endorsement, reselling unchanged. [API](https://www.pexels.com/api/documentation/): visible link to Pexels; 200 requests an hour |
| [Pixabay](https://pixabay.com/service/license-summary/) | Same idea | No unchanged resale; brands and people need care. [API](https://pixabay.com/api/docs/): keep results 24 h, say where they come from, no mass downloads |
| [Coverr](https://coverr.co/license) | Commercial use | No re-upload, no AI training; free API needs a credit |

**Risk for us:** a cutaway of a recognisable stranger next to a sales message can look like endorsement. Prefer objects, places, or the person's own photos [inference].

**What works badly, from its issues** [read issue titles, not every thread]
- Voice service refusing connections (error 403): several of the most-discussed issues ([514](https://github.com/harry0703/MoneyPrinterTurbo/issues/514), [570](https://github.com/harry0703/MoneyPrinterTurbo/issues/570)).
- Pictures that do not match the text ([452](https://github.com/harry0703/MoneyPrinterTurbo/issues/452), [690](https://github.com/harry0703/MoneyPrinterTurbo/issues/690)).
- The same clip repeated ([615](https://github.com/harry0703/MoneyPrinterTurbo/issues/615), [953](https://github.com/harry0703/MoneyPrinterTurbo/issues/953)). In June 2026 the maintainer reported a fix: a clip repeats only when there is not enough footage.
- Captions cut off, missing, or in the wrong script ([1232](https://github.com/harry0703/MoneyPrinterTurbo/issues/1232), [1901](https://github.com/harry0703/MoneyPrinterTurbo/issues/1901)).

**Better for us:** one search per sentence, in script order, and let the person approve the pictures. Do not send private script text to an online language model without asking.

## 7. Ranked experiments

Costs use 5 min per 3 s clip, or 6.5 with moving borders. All wait for P41. Each needs a pass rule written first.

| # | Experiment | Expected gain | GPU cost | Cheap check that can kill it | Already known? |
|---|---|---|---|---|---|
| 1 | **Is flicker luck?** Re-make known bad pieces with 2 other random starts, then "check and retry" | Large if luck; none if not | First check 0.4 h; full test (10 bad, 5 clean) 3.3 h | 4 bad pieces, 1 new start. If the jump returns within 2 frames in 3 of 4, stop | Best-of-N is known; not found tested for lip-sync |
| 2 | **Can our score find what the eye rejects?** Use the P40 and P41 answers and named faults | Needed for 1 and 5 | 0 | If it does not rank named-fault clips clearly above the others, do not build a picker on it | Scores exist; none validated for this |
| 3 | **Less face, same clip.** 45 s edited by hand: 100 %, 50 %, 30 % face, with captions; blind viewers | Possibly the largest for how it feels; halves computing | 0 with an existing clip | Show 2 people first. If cutaways annoy more than the faults, stop | Common practice; no good study found |
| 4 | **30-second sound break.** Our code still cuts sound into separate 30 s parts, and our 45 s chain passes the whole file | Removes a possible fault at 0:30 | 0, then about 1.6 h for one 45 s clip | CPU: compare sound features around 0:30 with overlapping cuts. No difference: drop it | Known bug: [101](https://github.com/bytedance/LatentSync/issues/101), [151](https://github.com/bytedance/LatentSync/issues/151) |
| 5 | **Repair only the bad 16 frames,** good frames held fixed | Medium to large; about 1 min per repair | 0.5 h for 10 faults, 2 tries | Only if 1 says luck. First 2 faults: if new seams show, stop | Principle known; this use not found |
| 6 | **Half the time:** DeepCache, and 10 passes with DPM-Solver++ | About 1.5 to 2 times faster; no better picture | 0.7 h for 4 clips; 2.5 h for 28 clips and both | 4 clips: drop an arm if jumps or detail get worse | Known; smoothness may suffer |
| 7 | **Steady face alignment:** smooth over time, no second rounding, full precision | Small to medium | 0.4 h for 4 clips; 3 h for 28 | Partly done: the shake is real but mostly cancels. If 4 clips show no change by eye, stop | Known (2612.05183, `D2`) |
| 8 | **Footage check before generating:** face size, angle, movement, light, sharpness, frame rate | Avoids hopeless clips | 0 | Run on existing clips. If bad clips do not stand out, only warn | HeyGen and Sync do it |

**Order:** 2, 4 and 8 use no GPU for their first check and can run beside P41. Then the short check of 1. Its answer decides whether 5 makes sense.

**Rule of thumb:** if flicker is luck, build "check and retry". If not, spend the time on 7, on input footage, and on hiding bad moments with cutaways.

## 8. What I could not verify
- Whether any company automatically re-makes bad output. Absence from public pages proves nothing.
- How HeyGen Avatar 6 avoids drift. Hedra, D-ID and Higgsfield details are thin.
- Any Turing-card (ours) speed for DeepCache, DPM-Solver++ or TensorRT on LatentSync.
- How far picking scores work between versions of one lip-sync model.
- The P41 held-out result: not available when I wrote this.
- My alignment check is one pass on 12 to 30 clips with simple tracking. Treat it as a hint.
