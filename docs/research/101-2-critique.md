# 101-2. Critique of the pain points (29 December 2026)

Step 2 of the loop in doc 101. I did not write 101-1. I opened the sources myself. Repairs are made in 101-1 and listed at its end.

## Verdict

The numbers in the report are mostly right: the review count, HeyGen's prices and the end of "unlimited" all hold. Several conclusions go further than the numbers, above all what people who never post want, why the free tool Duix stayed small, and whom to speak to first. "Free and as much as you want" is well supported as a reason for unhappy customers to **switch**; as a reason for **beginners to start** it is untested, and most of them cannot run the tool.

## The ten claims

| # | Claim in 101-1 | Mark | What the source really says |
|---|---|---|---|
| 1 | **108 bad HeyGen reviews; price or paying for mistakes in 50 of 104** | **holds** | See "My own count" below. I get 52 against 50. But they are 18 % of 608 reviews; 476 give 4 or 5 stars |
| 2 | **HeyGen's basic avatar is no longer unlimited on newer plans** | **holds** | [HeyGen's page](https://www.heygen.com/blog/is-avatar-iii-unlimited-on-heygen) says so. Missing in the report: people who kept an old plan still have it. The [15 May 2026 date](https://www.usagepricing.com/blueprint/activity/heygen-2026-05-15-unified-credit-model) comes from a price tracker that quotes HeyGen's help page |
| 3 | **$29 buys about 30 finished 30-second videos** | **weaker** | The sum is right: 600 credits, 40 a minute, 20 a video = 30 ([credit list](https://help.heygen.com/en/articles/15126059-how-to-use-credits)). It is the top for the *agent*. For the face alone, on your own film, it is 4 a minute = 300 videos. Unused credits last one more month. "15 if made twice" is the worst case: unchanged avatar scenes are not billed again |
| 4 | **Duix stayed small because easy was missing** | **weaker; the reason cannot be checked** | 35,619 downloads is right, but only for the last version. Its video part was fetched about 213,000 times on Docker Hub ([old name](https://hub.docker.com/r/guiji2025/heygem.ai) 125,400, [new name](https://hub.docker.com/r/guiji2025/duix.avatar) 87,879; fetches, not people). Last version September 2025. No source says why people left |
| 5 | **About 1 computer in 10, range 6 to 15 %** | **weaker** | See "Who can run it" below. I would say 1 in 10 *or fewer*, range 4 to 15 %, both ends guesses |
| 6 | **Hiring experiment is the best evidence for camera shyness (grade A)** | **wrong** | In the [paper](https://econpapers.repec.org/RePEc:exe:wpaper:2602) recording only *sound* scared off nearly as many. Video was 6 points worse, out of a fall of about 45. The authors blame fairness and competition |
| 7 | **Non-posters are not looking for something cheaper** | **wrong as stated** | No source given. The [HeyGen survey](https://www.heygen.com/the-state-of-ai-avatars-2026) it uses elsewhere has cost or return as the second doubt of non-users (43.3 %). The report left that out |
| 8 | **71.6 % filmed and never posted; editing named most (50.2 %)** | **holds, for HeyGen's users only** | Numbers right. The [press release](https://www.prnewswire.com/news-releases/seven-in-ten-small-business-owners-have-filmed-a-video-for-their-business-and-never-posted-it-302888402.html) says the people came from HeyGen's own community. The report says so too, then builds on it |
| 9 | **For owners, simple beats free (28 % against 19 %)** | **wrong conclusion** | [BrightLocal](https://www.brightlocal.com/research/smb-report-who-owns-marketing/) asked for all barriers to marketing. Nobody chose between simple and free. The seller sells marketing software |
| 10 | **Price did not stop HeyGen: over $200 million** | **holds, wording loose** | [HeyGen](https://www.heygen.com/blog/heygen-surpasses-200m-arr) reports a yearly *rate* of recurring income, not audited, with large firms in it |

Also checked: CapCut (332 of 450 bad, 257 by word search) holds. Pew holds: about half never posted, but it gives no reason. Creator burnout holds. "A third say help is weak" was **wrong**: that third mixes billing, cancelling and support; support alone is about one in six. Seven of the App Store voices were checked in the raw data; all are real, but voices 2 and 3 do not say they cancelled.

**My own count.** Apple's feed came back empty today, for every app and country I tried. I used the raw files step 1 had saved this morning; 15 of those reviews are also on Apple's public page today. I put labels on all 108 before opening the report.

| Theme (several allowed) | Report | Me | Same answer |
|---|---|---|---|
| Money in any form | 50 | 52 | 96 % |
| Does not work | 32 | 40 | 91 % |
| Billing, cancelling, support | 32 | 32 | 96 % |
| Waiting | 7 | 5 | 98 % |

The report feared that the price change of May 2026 swelled the money complaints. In the UK part, 7 of 16 bad reviews before that date were already about money, and 8 of 14 after. Tiny numbers, but price anger is not only new. And "broken, bad or not what I asked" together is 66 of 108, more than money alone (52) and the same as money, billing and cancelling together (67).

**Who can run it.**
- NVIDIA share is a fair start, because the tool is only made for NVIDIA. [Firefox](https://data.firefox.com/datasets/desktop/hardware/default/gpuVendor/index.json) has 14.1 % (21 December 2026) and it has been about 14 % since 2018.
- **Memory size:** the lips need at most 3.7 GB (doc 59), the voice 2.5 GB (journal). A 6 GB card should do. A 4 GB card is probably too tight.
- **Too high?** The report takes the share of big cards from gamers (Steam: 84 %, I get 86 %). Ordinary people have older cards. In Firefox only one NVIDIA family is common enough to be named: 1.7 % of computers.
- **Too low?** Firefox counts only the main chip. Laptops with two chips may be missed. No number found, so laptops against desktops stays open.
- **Per visitor it is worse.** Only 37.5 % of web visits come from a computer (the report's StatCounter number, not opened again). A tenth of that is about 4 visits in 100.
- It was never tried on a second computer.

## Reasoning errors, most serious first

1. **It speaks for people nobody asked.** What non-posters want comes from HeyGen's own users and from reviews by customers. People who never came are not in the data.
2. **The advice contradicts the finding.** Part (a) says two groups with two pains. Part (c) joins them again as "people who already tried once". One group found their film not good enough; the other met a price. One message will miss one of them.
3. **The ranking hides the biggest problems.** The score is multiplied by how well we solve a pain, so what we cannot solve sinks. Without that, "my computer is too weak" is first (25), and "looks fake" ties with editing (20). Price is fourth (16).
4. **One cause picked from many.** Duix may have stayed small because of quality, language, no advertising or no new versions.
5. **Satisfied people are left at the edge.** Four in five HeyGen reviews are good. By word search, "easy" or "simple" appears in 60 of 476 good reviews, "free" in 9. Rough, but it points to ease.
6. **Benefit is read as payment.** "71 % saved time" does not show that they pay for time.
7. **Survivors.** OBS and Audacity are free programs that made it. The many that did not are not counted.
8. **The scores are one opinion.** The report says so, yet the order looks like a result.

## What is missing

- **YouTube's own avatar.** Since April 2026 it makes clips of you, with your voice, inside the app ([help page](https://support.google.com/youtube/answer/16985237)). The page names no price. It lists Australia, Canada, New Zealand and the US, and [Europe was left out at the start](https://9to5google.com/2026/04/08/youtube-shorts-ai-avatar/). Clips are up to 8 seconds and marked as AI. This is the nearest rival for "free, and easier than us" in the US. Added to 101-1.
- **"I post and nobody watches."** In BrightLocal 23 % tried marketing and saw no result, 25 % doubt it helps. More free videos do not fix that.
- **The viewer.** A survey by Animoto (a seller) is reported to say that 36 % trust a brand less after an AI video. I saw only search summaries; the page refused me.
- **Phone-only and Mac people.** Most visitors; no group in the table.
- **People who speak another language or have an accent.** Two UK reviews complain about wrong accents. We make Spanish, so this may be a real group.
- **Fear of installing an unknown program.** Named only in passing, never measured.

## The strongest case against the main conclusion

People do not lack a free tool; they lack a good result without effort. HeyGen charges, and its reviews are four fifths good. One happy customer knows the free tools and still pays, because it is easy and nearly always right. Bad reviews complain about broken or poor videos at least as often as about money. We ask for a gaming computer, a large download and 12 minutes a try, and have no installer and no help. For most people that costs more than $29.

"Speak first to those who tried once" makes it worse. They have been let down before, they compare us with HeyGen, and nothing shows that they own the right computer. The people who do own it are mostly gamers and tinkerers, who can already use free tools. Meanwhile YouTube offers an easy version inside an app people already have.

**What would settle it:** show five to ten real people the same video with two lines, one about "free, no limits" and one about "you, without filming again". Ask which they would try, and look at what computer they own.

## Three lists for the next step

**SAFE TO SAY**
- HeyGen's Creator plan costs $29 a month and comes with 600 credits; the basic avatar is no longer unlimited on newer plans (checked 29 December 2026; check again before publishing).
- There, each new version uses credits. Here it uses time on your computer.
- No credits, no visible watermark, no subscription: your own computer does the work.
- It needs a Windows computer with an NVIDIA card. Say it before the download.
- About 12 minutes for one video on our laptop.
- Bring your own script and it is said word for word.
- In the bad reviews we read, about half are about money.

**SAY ONLY AS A GUESS**
- About one computer in ten, perhaps fewer, can run it. 6 GB on the card should be enough.
- People who tried once are the best first audience.
- Camera shyness is what keeps many people from posting.
- Being hard to install is what held other free local tools back.
- "Runs on your own computer" is a worry for beginners and a reason to believe "free".
- One changed line takes about 4 minutes (tried very few times).

**DO NOT SAY**
- "Free for everyone", "works on any computer", "unlimited" without naming the time it takes.
- "HeyGen charges you for failed videos." HeyGen denies it.
- "HeyGen gives you only 30 videos a month." With its simple avatar it is far more.
- "Most HeyGen users are unhappy." Four in five reviews are good.
- "7 in 10 business owners film and never post", without adding that they were HeyGen's users.
- "Science shows people fear the camera", with the hiring study.
- "Simple beats free", "people do not care about price", or any reason why Duix stayed small as a fact.
- "The only free one", or "nobody else does this". Duix and YouTube exist.
- "Nothing leaves your computer", if ChatGPT, Claude or ElevenLabs is used.

## What I could not check

Apple's live feed (empty today). Animoto, its press release and PetaPixel (error 403). Reddit, Trustpilot and G2 were left alone, by rule. The laptop share with a second NVIDIA chip: not found. The Steam numbers were redone; Canva, OBS, Audacity, Upscayl, Affinity, Adobe, Zoom, Hacker News and the six local tools' pages were not opened again. Both readers of the reviews are AI.
