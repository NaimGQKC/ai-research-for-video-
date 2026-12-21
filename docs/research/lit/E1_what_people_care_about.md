# E1 - What people actually care about in AI talking-head / avatar / dubbed video

Written 2026-12-21. Tags: [read page] = I fetched and read the page; [abstract only] / [search snippet] = only a summary or search result seen; [anecdotal] = reviews/forums; [inference] = my reasoning, not a source. No statistic here is invented; "not found" means I searched and did not find it. Several fetches returned truncated pages, so many items are [search snippet] only; those need a second check before use in a paper.

## 1. Which flaws viewers notice and punish first

Honest summary: **there is no good study that ranks flaws (lips vs voice vs eyes vs skin) for modern AI talking heads. Not found.** What exists is indirect.

- **Audio-visual timing is a hard, old, well-measured limit.** ITU-R BT.1359-1 puts detectability of audio/video offset at about +45 ms to -125 ms and acceptability at about +90 ms to -185 ms (sign convention differs between sources; ITU says positive = sound early) [search snippet; ITU PDF not read]. A separate source puts detection at about 35 ms audio-early or 100 ms audio-late [search snippet]. Lip movement makes sync errors easy to see [search snippet, arXiv 2212.01686]. Relevance: timing offset is a cheap thing to get right and viewers are sensitive to it.
- **Uncanny valley and timing.** Tinwell et al. (113 participants, human vs realistic virtual talking head, varied onset offsets): people were more sensitive to uncanniness when audio led video than when video led audio [search snippet, abstract level; the page returned 403]. Old (2015) and a virtual character, not a diffusion lip-sync.
- **AI avatars, qualitative.** A 2025 SimulaMet study (N=70) found participants reporting uncanny effects and persistent audio-visual sync problems; high-arousal emotions depend more on audio-visual congruence [search snippet].
- **AI-translated marketing video (HeyGen).** Journal of International Marketing, Dec 2025, two experiments (Indonesian; US/UK consumers): AI-translated videos rated less natural and less native-sounding than human speakers, but viewers were equally likely to like, share or comment. Sample size not stated; lip movement not separately reported; purchase intent and trust not measured [read page, press release only].
- **Voice may matter more than the lips for overall judgement.** Sony Research India's DubScore paper (30 raters, 1,350 ratings, AI-dubbed clips): a model using audio alone predicted human quality ratings with PCC 0.68, video alone 0.05, audio+text+video 0.76. Caveat: the video model was weak, clips were Hindi/English dubs, per-aspect results not reported, so it does not prove viewers ignore the mouth [read page, preprint, not peer-reviewed].
- **Human dubbing literature suggests viewers are less lip-sensitive than cinema folklore claims.** Eye-tracking work finds a "dubbing effect": viewers avoid looking at mouths when watching dubbed content [search snippet]. Disney Research found out-of-sync clips got lower performance ratings [search snippet]. [inference] Implication: for dubbed content, a plausible and consistent mouth may beat a perfect one; our metric (closure on B/P/M) may be stricter than what viewers punish. This is a hypothesis to test, not a finding.
- **Voice naturalness.** Lavan et al. 2025, PLoS One (about 50 raters per experiment, ElevenLabs): generic AI voices were rated less real than human; **cloned voices from ~4 min of speech were rated about as real as human, with near-chance human/AI discrimination**; AI voices rated more dominant; findings may not hold for listeners who know the speaker [read page]. A Scientific Reports study reports AI voices matched to identity about 80% of the time and detected as AI only about 60% [search snippet]. Implication: a *cloned own voice* is largely solved; a stock TTS voice is the more likely tell. This fits the owner's note that the computer voice sounds fake.
- **Eyes and head motion.** Gaze/eye contact is called a known gap that can cause discomfort and uncanniness [search snippet, 2026 ETRA paper]; realistic head movement improved avatar interaction quality [search snippet]; generative models can produce exaggerated motion that reduces realism despite accurate lips [search snippet]. Blink, skin, teeth, background: no ranking found.
- **Disclosure can cost trust.** Mixed results: several 2025-26 studies find AI disclosure lowers ad credibility/purchase intent; others find clear role disclosure helps. None tested an avatar spokesperson [search snippet only]. Treat as unresolved.

## 2. What customers complain about and praise [anecdotal unless stated]

- **HeyGen.** Trustpilot 4.3 over 6,087 reviews [read page]. Praise: ease of use, realistic avatars and cloned voices, time saving, good lip-sync and captions. Complaints: credits consumed by failed or flawed generations and re-paying to fix them (one reviewer reports losing 979 of 1,000 credits), distorted hands/faces/text, ignored instructions, refunds refused, support contradicting itself [read page, anecdotal]. G2 reviewers split: some call its lip-sync unmatched, others say lip-sync degrades quality or quality drops after the included minutes [search snippet]. Credit cost per minute figures differ by source (not reliable).
- **Synthesia.** G2 4.6 over about 2,748 reviews; top dislikes: unnatural/stiff avatars (~350 mentions), robotic voice, limited expressiveness, pricing too high for small businesses, strict content moderation [search snippet, anecdotal].
- **Captions/Mirage.** Trustpilot 1.5 over 96 reviews: billing, forced migration, support; nothing specific on dubbing quality [search snippet, anecdotal].
- **Descript.** G2 4.6 over 893 reviews; complaints are credit-metering changes, transcription/edit issues, and support [search snippet, anecdotal].
- **D-ID, Sync Labs, ElevenLabs dubbing, Arcads.** No independent user complaints found. Sync Labs is a lip-sync API; its dubbing uses ElevenLabs voice (vendor post) [search snippet]. Arcads: only vendor material.
- **Pattern [inference]:** complaints are mostly about **billing/credit risk, failed generations, and "feels artificial"**, not about a specific lip phoneme. Praise is about speed and not having to film. A predictable-cost, retry-without-paying local tool is itself a selling point.

**What small-business owners ask for.** Evidence is thin. NAR 2025 Technology Survey: about 41-46% of agents use AI-generated content (figures differ across coverage), 23% daily; top concern accuracy (63%, RPR survey n=225) [search snippet]. Nothing found on avatar video demand by agents. For physiotherapists, found only clinical/rehab-video research and vendor case studies, nothing about social content. HeyGen's real-estate pages claim fake-looking video can hurt credibility more than none, and push "your own face and voice" as the hook [search snippet, vendor, promotional]. **I found no real demand data for the three target niches; interviews are required (section 6).**

## 3. Market and price points (what "cheap" must mean)

From vendor pricing pages fetched 2026-12 (US dollars; plans change):
- HeyGen: Free (3 videos/month, 1 min max, watermark); Creator $29/mo ($24 annual), 1080p, custom avatar with own voice and likeness, 175+ languages; Pro $49; Business $149 + $20/seat [read page].
- Synthesia: Free 10 min/month; Starter $19/mo ($14 annual, about 12 min/month, 1080p, 3 personal avatars); Creator-tier "Pro" $89/mo ($59 annual, about 60 min) [read page, partly unclear table].
- ElevenLabs: Starter about $6/mo (instant voice cloning, commercial licence); Creator $22; Pro $99. Dubbing costs 2,000-3,000 credits per minute, so about 10-15 min dubbing on Starter [read page, dubbing minutes derived by the fetch tool].
- D-ID: prices not retrievable; watermark on Trial/Lite [read page].
- [inference] Real benchmark for a small business: **about $20-30 per month for a few minutes of 1080p own-face video**, with watermark-free output only on paid tiers. Our "EUR 0 marginal cost" is only meaningful if quality is at or above those plans' Avatar/Lipsync output and the workflow takes less effort than uploading a script. HeyGen also sells a 175+ language dub; language breadth is a baseline expectation.

## 4. Trust, disclosure, consent

**EU AI Act Article 50.** [read page, artificialintelligenceact.eu + Goodwin summary]
- 50(2): *providers* of AI systems generating synthetic audio, image, video or text must mark outputs machine-readably and detectably; not required for assistive editing that does not substantially alter input.
- 50(4): *deployers* must disclose that deepfake content ("AI-generated or manipulated image, audio or video content that resembles existing persons ... falsely appear authentic") is artificial. For evidently artistic/creative/satirical/fictional works the duty reduces to disclosing existence in a way that does not hamper enjoyment.
- 50(5): clear and distinguishable, at latest at first exposure, accessible.
- Dates: transparency provisions applicable **2 August 2026**; generative systems already on the market before that date got until **2 December 2026** for the marking duty (already passed as of today); deepfake disclosure (50(4)) was not delayed [search snippet + Goodwin]. Digital Omnibus status (adopted vs provisional) conflicting in sources; unconfirmed. Fines up to EUR 15M or 3% of turnover (Art 99(4)) [read page, Goodwin].
- Commission Guidelines on transparency adopted 20 July 2026 [read page, Goodwin]. Final Code of Practice on transparency of AI-generated content published 10 June 2026, voluntary; deployer label = EU icon "AI" in a visible corner, repeated at intervals for long video, spoken disclaimer for audio-only; providers: at least two machine-readable layers (signed metadata + imperceptible watermark) plus free detection; proportionality for SMEs; interoperability commitment by 2 Feb 2027 [read page, DLA Piper summary; not the code itself].
- [inference] A real-estate agent publishing a clone of their *own* face and voice is arguably a deployer of a deepfake (it resembles a real person), so would need a label. A tool vendor would be the provider and need marking. For personal research use this is academic, but the product shape must carry a label from day one.

**Spain.** The AI governance bill (anteproyecto March 2025; reported May 2026 as sent to Congress as an organic law) treats failure to label AI-generated text, video, audio as a serious infringement, with AESIA (A Coruña) supervising. Fine figures in press conflict (up to EUR 35M vs 7.5M); not verified [search snippet only; official PDF could not be parsed]. Separately, the Justice Ministry's draft replacement for the 1982 honour/image law reportedly makes AI use of a person's voice or image for advertising without authorisation unlawful and bans non-consensual deepfakes; age of consent for image 16 [search snippet; draft, not law; not verified]. Current law: LO 1/1982 protects image and voice [search snippet, academic].

**Platforms.**
- YouTube: disclosure required for realistic content that makes a real person appear to say or do something they did not; **not required** for "cloning one's own voice for voiceovers or dubs", upscaling, sharpening, audio repair, captions, background blur; repeated non-disclosure can mean removal or YPP suspension [read page].
- TikTok: label required for AI content with realistic images, audio or video; auto-labels cannot be removed once applied [search snippet of official page; full page not readable].
- Meta: may require an AI label for photorealistic video or realistic audio; penalties possible; a Dec 2026 report says undisclosed content will not be recommended [search snippet; secondary outlets, unverified against Meta's site].

**Compliant workflow [inference from the above]:** (1) written consent from the person whose face and voice are cloned, covering purpose, platforms, duration and revocation; (2) never clone a third party; (3) embed C2PA/signed metadata and a visible "AI" mark; (4) tick the platform's AI toggle; (5) keep consent and generation logs; (6) for listings, do not alter the property or imply statements the agent did not make. Needs a lawyer before commercial use.

## 5. Formats

- Vertical 9:16, 1080x1920 is the convention for Reels, Shorts and TikTok; 720x1280 is called minimum acceptable [search snippet, third-party guides; no official page read].
- Length: no consensus. TikTok analysis of 8M brand videos: ~30 s best engagement rate, 2-3 min most views [search snippet, Socialinsider]; Hootsuite suggests 15-45 s for Reels/Shorts [search snippet]. All vendor analyses.
- Sound off: Verizon Media/Publicis 2019 survey (5,616 US adults 18-54): 69% watch with sound off in public; 80% of caption users are not hearing-impaired; 37% more likely to turn sound on if captions exist [search snippet]. The "85% of Facebook video silent" claim is old and secondhand. [inference] Captions are expected, and for sound-off viewing the **mouth matters less and captions matter more**.
- Spain: Instagram 57.9% and TikTok 31% of regular users; WhatsApp 94.6% of internet users (CNMC panel, Q4 2025) [search snippet of an official source]. WhatsApp is the main channel for sending clips to clients [inference].
- Mouth size: not found. [inference] In a talking-head at 1080x1920 with the face filling about half the width, the mouth is roughly 150-250 px wide, on a screen about 6 cm wide: small and moving fast. Small flaws will mostly be seen as "blur" or "wrong rhythm" rather than as wrong phoneme shapes.

## Implications for our research priorities (ranked)

1. **Own-voice cloning quality and audio naturalness** before more lip work: voice drives overall ratings in the one quantitative study found, and cloned voices pass human tests while stock TTS does not.
2. **Timing offset within about -125/+45 ms** (check sign): cheap, well-defined, already partly tested in our offset runs.
3. **Overall mouth sharpness and temporal consistency** at 1080x1920 (our tight-paste win), judged at phone size.
4. **Captions as part of the output** (burned-in, Spanish and English): expected format, hides small lip errors.
5. **Eye contact, blinks, head motion** (unranked in literature; likely where "stiff" reviews come from): test cheap preservation of the source's motion.
6. **Compliance by design:** embed C2PA metadata, an "AI" corner mark and consent template; makes us ahead of the Article 50 duties.
7. **Failure-safe cost model:** no paid retries, local render time per 15-30 s clip; that attacks the loudest customer complaint (credit loss).
8. **Closure on B/P/M** stays as an internal metric, but validate with viewers whether it predicts ratings; do not spend more until it does.

## Questions we should ask real agents / physios (10)

1. Show me the last video you posted: how long did it take and what did it cost?
2. Would you use your own face and voice, or a stock presenter? Why?
3. Would you be comfortable with an "AI" label on the clip? Would clients mind?
4. Which platforms and formats do you actually post to (Instagram, TikTok, WhatsApp, listing portal)?
5. Which languages do you need (Spanish, English, others)? Do clients abroad get dubbed versions?
6. How long are your clips, and how many per month?
7. What would make you reject a clip: voice, lips, eyes, blur, background?
8. Would you pay per clip or per month, and what price feels fair?
9. Do you need captions burned in? Which style?
10. Who approves the script and what compliance/privacy rules (clients' homes, patient content, consent) worry you?
