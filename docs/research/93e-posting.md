# 93e. From finished video to posted, and the numbers back (29 December 2026)
**Question:** what is the simplest reliable way from "video finished" to "posted on Instagram, TikTok, YouTube Shorts, LinkedIn", and back to "how did it do"?
**Marks:** [R] = page read directly (most by an automatic page reader, key rules checked word for word). [S] = seen only in search results. [G] = our guess. **Nothing here was tried on a real phone or account.** Not legal advice.

## Short answer
1. **Version one: the person posts by hand.** We give a page with the video, the text ready to paste and a short list of switches. No approvals, no cost.
2. **People who work through an AI can post through Buffer, today.** Buffer is free for 3 accounts and has its own MCP server (the plug for AIs). Our server only has to hand over a video link, the text and "this is AI". We need no approval from anyone.
3. **Version two: connect Instagram ourselves, only Instagram.** It gives test posts to strangers (trial reels), the AI label, the skip rate and the watch time.
4. **The AI label is a must on Instagram and TikTok, and safest on YouTube.** On Instagram a missing label means the video is no longer shown to new people. EU law asks for it too, since 2 August 2026.
5. **For the numbers, a screenshot is better than Instagram's API** (the official door for programs): the app shows the curve of who keeps watching, the API does not.

## 1. Posting by program, per platform
| | Instagram | TikTok | YouTube Shorts | LinkedIn |
|---|---|---|---|---|
| Account needed | professional (business or creator) [[R]](https://developers.facebook.com/docs/instagram-platform/content-publishing/) | any | a channel | any; company pages need another permission [[R]](https://learn.microsoft.com/en-us/linkedin/marketing/community-management/shares/videos-api?view=li-lms-2026-11) |
| Approval for us | app review for other people's accounts; none for your own [[R]](https://developers.facebook.com/docs/instagram-platform/app-review); also business check [S] | app review, then a separate audit | Google check of the app; before it, at most 100 users ever [[S]](https://support.google.com/cloud/answer/7454865) | none found for posting: "Share on LinkedIn" is added in the portal [[R]](https://learn.microsoft.com/en-us/linkedin/consumer/integrations/self-serve/share-on-linkedin) |
| Before approval | only your own accounts | 5 users a day, private accounts, private posts [[R]](https://developers.tiktok.com/doc/content-sharing-guidelines/) | **public posts allowed since 2 November 2026** [[R]](https://developers.google.com/youtube/v3/revision_history) | works |
| Time | dashboard says most within 10 days, one developer waited 13 [[R]](https://developers.facebook.com/community/threads/2119529588613973/); plan 3 to 6 weeks [G] | days to two weeks for the review [[S]](https://developers.tiktok.com/doc/getting-started-faq); audit "weeks, and variable" [[R, a seller]](https://bundle.social/blog/tiktok-api-approval); plan 4 to 8 [G] | 3 to 5 working days, or months, Google says both [S]; plan 1 to 4 weeks [G] | days [G] |
| Limit | 100 posts a day (the same page also says 50) | about 15 a day per person | 100 uploads a day for our whole app [[R]](https://developers.google.com/youtube/v3/docs/videos/insert) | 150 calls a day per person |
| Video file | must sit at a public web address; the direct upload is only for apps with Facebook Login for Business | upload or web address | upload | upload |
| Without a person? | yes | no: must see a preview, choose who can watch (nothing pre-selected) and agree | yes | yes |
| AI label by program | yes, `is_ai_generated`, new since 22 June 2026 [[R]](https://developers.facebook.com/documentation/instagram-platform/changelog.md) | yes, `is_aigc` [[R]](https://developers.tiktok.com/doc/content-posting-api-reference-direct-post) | yes, `containsSyntheticMedia` [[R]](https://developers.google.com/youtube/v3/docs/videos) | no field found |
| Music by program | yes since 1 June 2026, smaller choice than the app, Facebook Login only [R, same changelog] | commercial library only [R] | not found | no |
| Cost | 0 | 0 | 0 | 0 |

- **Trial reels:** from 200 followers with a professional account, 1,000 with a personal one; the account must be public [[R]](https://help.instagram.com/1013292530224018/). Posting them by program works (`trial_params`) [R].
- **TikTok "send to inbox":** the video lands in the person's TikTok and they finish it there; at most 5 waiting per day [[R]](https://developers.tiktok.com/doc/content-posting-api-reference-upload-video). **The draft carries neither the text nor the AI label** [[R, Upload-Post]](https://docs.upload-post.com/api/upload-video). So it saves little compared with the share button.
- TikTok refuses tools made only for your own team's accounts, and forbids logos, links or advertising text burned into the video [R, guidelines].

## 2. Services that already have the approvals
| Service | Free | Paid | MCP | Remarks |
|---|---|---|---|---|
| **Buffer** [[R]](https://buffer.com/pricing) | 3 accounts, 10 waiting posts each (Shorts: 2 [[S]](https://support.buffer.com/articles/buffer-pricing-and-features-6pJrOPuzIt)), numbers for 30 days | $5 per account a month | yes [[R]](https://developers.buffer.com/guides/integrations/mcp.md) | **our pick**; AI label field for Instagram, TikTok, YouTube, and trial reels [[R]](https://developers.buffer.com/llms-full.txt); average watch time for TikTok and Reels; files up to 100 MB |
| Metricool [[R]](https://metricool.com/pricing/) | 1 brand, 20 posts a month, **no LinkedIn** | from €16 | yes, also free | AI label not found |
| Zernio (formerly Late) [[R]](https://zernio.com/pricing) | 2 accounts | $6, then $3, then $1 per account a month | yes | built for programs; TikTok gives even the watching curve if connected as a business app [[R]](https://docs.zernio.com/llms-full.txt) |
| Upload-Post [[R]](https://www.upload-post.com/pricing) | 10 posts a month, **no TikTok** | $24 a month (or $16 paid yearly) | yes, also free | used by [MoneyPrinterTurbo](https://github.com/harry0703/MoneyPrinterTurbo) [R] |
| Postiz [[R]](https://postiz.com/pricing) | 7 days | from $29 | yes | AGPL-3.0 licence, own server possible, **but then you need your own approvals at every platform** [[R]](https://github.com/gitroomhq/postiz-app) |

- **If we paid for users** (3 accounts each, 100 users): Zernio about $518 a month, Upload-Post $4 to $5 per user at that size [our sums]. A free app cannot carry that. The user's own free Buffer account costs us nothing.
- **Claude Free allows only one connector added by link** [[R]](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp). Ours takes that place. Buffer is in Claude's own list [[R]](https://buffer.com/resources/how-to-post-on-social-media-from-claude/); whether list entries count too is not stated. Test it.
- **Not checked by hand:** that Buffer's MCP really passes the AI label on. The field is in its API; its MCP page does not mention it.

## 3. Posting by hand
**Getting the file onto the phone**
| Way | Works for | Verdict |
|---|---|---|
| **Code to scan, opens a page with a Share button** | web version, iPhone and Android | **best.** The browser can pass an mp4 to other apps, but only from an https page and after a tap [[R]](https://developer.mozilla.org/en-US/docs/Web/API/Navigator/share). Not every browser can; then show "Download" |
| Code to scan, page served by the laptop over Wi-Fi | laptop version | no https, so **no Share button**, only download. Windows may ask about the firewall [G] |
| AirDrop | Mac to iPhone only | our laptop version runs on Windows, so no |
| Google Drive | all | works, more steps, needs an account |
| WhatsApp to yourself | all | usually squeezes the video; only as "document" [G] |
| **Not moving it at all** | laptop | TikTok Studio, YouTube Studio and LinkedIn accept uploads in the browser. Instagram too [[R]](https://help.instagram.com/225190788256708), **but its AI switch does not exist on computers** [[R]](https://help.instagram.com/761121959519495) |

**Does posting by program cost viewers?** Best data found: a seller of such a service compared 2.7 million posts, same account, same week, same format [[R]](https://zernio.com/blog/do-scheduled-posts-get-less-reach.md).
- Instagram 9% fewer views, TikTok 8% fewer (11% under 1,000 followers), LinkedIn no difference, YouTube more (small channels +50%). They call anything within 7% noise.
- Posts marked as AI did as well as the same account's other posts.
- Strength: **medium.** Huge sample and partly against their own interest, but not an experiment. Instagram's head said in 2025 that planning tools do not hurt [S, second hand].
- So a small loss is possible for exactly our users, small accounts. One more reason to start by hand.

**Music:** businesses on TikTok may only use its commercial library; known songs to advertise a business are a legal risk even from a private account [[S]](https://ads.tiktok.com/resources/help/article/how-to-use-the-commercial-music-library?lang=en-GB). No solid proof found that music from the app brings more viewers to talking videos. Our video must work without it; adding a song stays optional.

## 4. AI labels
| | Must we label our videos? | What happens without | Does the label cost viewers? |
|---|---|---|---|
| **Instagram** | **Yes.** Named examples: AI video "that features a real person", realistic AI speech [[R]](https://help.instagram.com/761121959519495) | not recommended to new people any more; repeat it and the whole profile drops out. Announced 2 December 2026 [[R]](https://techcrunch.com/2026/12/02/instagram-cracks-down-on-undisclosed-realistic-ai-generated-content/) | Instagram says no |
| **TikTok** | **Yes.** Named example: a real person speaking whose image, voice or words were changed by AI [[R]](https://www.tiktok.com/support/faq_detail?id=7636670084747893268&category=web_posts) | may be removed | TikTok says no |
| **YouTube** | **Choose Yes.** Cloning your own voice alone is exempt, but "a real person appears to say something they didn't" is not [[R]](https://support.google.com/youtube/answer/14328491). Our lips are made too | label by force; removal if repeated | YouTube says no |
| **LinkedIn** | no switch found. It shows a sign if the file carries C2PA data (a signed note on where a file comes from) [[R]](https://www.linkedin.com/help/linkedin/answer/a6282984) | since 2026 readers can report "AI slop" [[S]](https://news.linkedin.com/2026/keeping-conversations-real-on-linkedin) | unknown. Write it in the text |

**EU law (AI Act, article 50), read in the Commission's final guidelines [[R]](https://eur-lex.europa.eu/eli/C/2026/6005):**
- **In force since 2 August 2026.** Only the hidden marking of *older* tools was delayed, to 2 December 2026. A new tool like ours gets no delay.
- **A video of yourself counts.** Their example: a realistic AI double of a company boss congratulating staff. Private use is exempt; a business is not. We found no exception for "it is my own face".
- **Two duties.** The *user* must tell viewers visibly, at first sight. *We* must put a hidden mark into the file. The hidden mark does not replace the visible one. Being free or open source does not exempt us.
- **Fines** go up to €15 million or 3% of turnover; for small firms the lower of the two.
- **Not settled:** whether the platform's own label is enough for the user's duty. We found no source that says so.
- **Spain:** the national law reached Congress in June 2026 and names AESIA as the watchdog for this [[R]](https://finreg360.com/alerta/el-congreso-inicia-el-tramite-del-proyecto-de-ley-organica-para-el-buen-uso-y-la-gobernanza-de-la-inteligencia-artificial/). No sign that it has passed. The EU rule applies anyway.

**What our tool should do by itself**
1. **A small text in the picture for the first 2 to 3 seconds:** "Voz e imagen creadas con IA" / "Voice and image made with AI". No logo. On by default [length and size: G].
2. **One line in the post text,** same words. This covers LinkedIn.
3. **The label switched on** whenever we or Buffer post, and as a reminder in the hand list. By program it cannot be changed later on Instagram [R, Zernio].
4. **A hidden mark in the file.** The EU's voluntary code wants two layers: signed data and an invisible watermark [[R]](https://www.freshfields.com/en/our-thinking/blogs/technology-quotient/eu-ai-act-unpacked-33-the-final-code-of-practice-on-transparency-of-ai-generate-102n4yx). Start with the simple IPTC tag (a plain "made by AI" note in the file), which Instagram was found to read in pictures [[S]](https://iptc.org/news/ai-disclosure-on-social-media-a-work-in-progress/); then a free watermark. A trusted C2PA signature needs an admission procedure [[S]](https://www.ssl.com/article/how-to-submit-to-the-c2pa-conformance-program/), so later. **This is the one open legal job before we give the tool to others.**

## 5. The numbers coming back
| | By program (official) | In the app |
|---|---|---|
| **Instagram** | views, reach, likes, shares, saves, **average watch time, skip rate (first 3 seconds)**; up to 48 hours late; **no curve** [[R]](https://developers.facebook.com/docs/instagram-platform/reference/instagram-media/insights/) | the same plus the **curve** [[S]](https://metricool.com/instagram-reel-analytics/) |
| **TikTok** | only views, likes, comments, shares [[R]](https://developers.tiktok.com/doc/tiktok-api-v2-video-object). Watch time and curve only through the business door that Zernio uses | watch time, curve [G] |
| **YouTube** | average time, share watched and the **curve** [[R]](https://developers.google.com/youtube/analytics/metrics); "viewed or swiped away" is not in the list | all of it [[S]](https://support.google.com/youtube/answer/12220281) |
| **LinkedIn** | views, viewers, watch time, only after a separate approval [[R]](https://learn.microsoft.com/en-us/linkedin/marketing/community-management/community-management-overview) | same |

**Least effort without a connection: one screenshot.** When the person asks for the next video, we first ask: "How did the last one do? Send me a screenshot of its numbers, or say skip." Their AI reads views, skip rate and average time and stores them through one small tool (`save_result`). Reading errors are possible, so the AI repeats the numbers once. No reminders, no login, and it works on all four platforms [G, test with 10 real screenshots].

## 6. The exact taps (built from the help pages, not tested; count them on a real phone)
**First, both ways:** scan the code (web version on the phone: skip this), tap **Copy text**, tap **Share**.
- **Instagram, about 8 taps:** choose Instagram > Reel > Next > paste text > switch on **Add AI label** > Share. With 200+ followers: **Trial** before sharing.
- **TikTok, about 8 taps:** choose TikTok > Next > paste text > **More options** > switch on **AI-generated content** > Post.
- **YouTube, easier on the computer:** studio.youtube.com > Create > Upload > drop the file > title > **AI use: Yes** > not for children > Public.
- **LinkedIn, easier on the computer:** Start a post > video > paste text (the AI line is already in it) > Post.
- **With an AI and Buffer, 1 sentence:** "Post it on Instagram and TikTok tomorrow at 9." The AI shows text, time and label; the person says yes. Once before: open a Buffer account, connect the networks, make Instagram a professional account (about 10 minutes [G]).

## 7. Recommendation
**Version one (days of work):**
1. A "Post it" page per video: player, Copy text, Share, Download, and the four short lists above with the AI switch in bold. Laptop version: a "show file" button plus the Wi-Fi code.
2. AI text in the picture, AI line in the post text, hidden tag in the file.
3. `video_status` also returns an https link, the text and "AI: yes", so that Buffer can take it. Web version only; from the laptop Buffer needs an AI that can send files.
4. `save_result` for numbers from a screenshot.

**Start with one platform: Instagram.** It has trial reels and the skip rate, our main measure. Offer the same file for the others as extras.

**Version two (4 to 8 weeks, mostly waiting), only if people really post every week:** our own Instagram connection: three openings as trial reels, read the skip rate after two days, tell the person which opening won. Needs a business behind the app for Meta's check [S]. YouTube second (easy now). TikTok through Buffer or by hand.

**Do not build:**
- a calendar or planner (Buffer does it for free);
- our own TikTok posting (long audit, forced screens, no watch time in return);
- a self-run Postiz (the approvals stay with us);
- robots that click in the person's account, or posting without a yes;
- a paid posting service on our bill;
- a switch that quietly removes the AI label.

**Test first:** (1) Share button with a real 30 s file on one iPhone and one Android; (2) our link into Buffer through Claude Free, and does the AI label show up; (3) ten screenshots read by Claude and ChatGPT.
