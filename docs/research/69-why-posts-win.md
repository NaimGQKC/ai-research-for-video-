# Packaging, and why some posts win (2026-12-27, evening)
The owner: voice and picture are good enough. Now the packaging: a product that beats what is on the market, for business owners who want to be on social media with their own face. Special interest: posts that do far better than the same account's usual ones, and WHY, because existing tools show the first but not the second.

## 1. Study P66: what goes with a post beating its own account's normal (rules written before any view count was looked at)
**Data.** `lingbow/tiktok-video-engagement-1m` (Hugging Face, CC BY-NC 4.0, Zhang, Xie and Wang 2026): 1,035,817 TikTok videos of 4,926 creators, June 2024 to March 2025, views day by day for 30 days. Used here to learn, not shipped in a product. Only text and numbers, no pictures or sound: what the video looks like stays unknown. Only structure and coverage were looked at before this was written.

**Sample.** English, not an advert, length known, a view count on day 7, creators with 30 or more such videos and a middle follower count of 1,000 to 100,000 (small accounts, like our users). All sizes as a second look.
**Measure.** ln(views on day 7 + 1), compared only with the SAME creator in the SAME month (creator-by-month averages taken out). Second measure: shares per view, ln((shares+1)/(views+100)).
**Hit** = at least 5 times the middle of the same creator's 10 previous videos.

**Features, all put in together (18):** text on screen: any; caption: 1 to 5 words, over 30 words (against 6 to 30); question; a digit; "you/your"; negative word (never, stop, don't, worst, mistake, wrong, hate, avoid, bad, not); "how to / tips / ways"; "POV / when you"; first person (I, my); call to act (follow, comment, link, share, tag); generic tags (fyp, foryou, viral and the like); 5 or more hashtags; own sound ("original sound"); length under 10 s, 10 to 20 (against 20 to 40), 40 to 90, over 90. Text features look at caption and on-screen text together, hashtags removed.

**Rules.**
1. Creators are split at random (seed 1) into halves. A feature counts only if, in BOTH halves, the direction is the same, the effect is at least 10 % in views, and p < 0.05/18 with errors clustered by creator.
2. Naive comparison: the same regression without taking the creator out. Reported side by side: this is what a tool sees when it compares strangers.
3. False-alarm control: features shuffled inside each creator-month must yield 0 or 1 of 18.
4. "What hits have in common": the share of hits with each feature, next to the share among all posts. This is how a list of "secrets of viral videos" is made.
5. How much can be known at all: a model trained on half the creators ranks the other half's posts inside each creator-month. Reported: how often it ranks a hit above a normal post (50 % = coin toss).
6. **Does it pay to repeat your own hit?** For each hit, the creator's next 10 posts are split into "like the hit" (share at least 20 % of the unusual words and tags; words in more than 30 % of the creator's posts do not count) and "different". Measure: views against the creator's normal from BEFORE the hit. Control: the same split after ordinary posts (0.5 to 2 times normal). Repeating pays if like minus different after hits is above the same difference after ordinary posts, 95 % interval (resampled by creator) above 0, in both halves.

All of this shows what goes together, not what causes it: a creator may put more care into some posts. Only posting two openings of the same video tests a cause.

## 2. Results of P66 (`results/p66_posts.txt`, `p66_posts_all_sizes.txt`, `p66b_repeat.txt`)
Main sample: 324,977 posts of 2,096 accounts, middle 7,668 followers, middle 542 views on day 7. 5.9 % of posts are hits.

- **Wording explains almost nothing.** Of 18 features one passes: text on screen, +15 % views (+16 / +14 % in the halves; +14 % over all account sizes). Questions +1 %, digits +1 %, "you" 0 %, negative words +6 %, "POV" +8 %, under 10 s +8 %: below the 10 % rule. A call to act -10 % passes only over all sizes (-12 %). Shuffled features: 0 pass.
- **A trained model is close to a coin toss.** From wording, length, tags and time of day it explains 0.5 to 0.8 % of the spread inside an account and ranks a hit above a normal post 55.6 % of the time. The model never saw picture or sound, so this says nothing about those.
- **Comparing strangers misleads.** Without taking the account out, text on screen looks like +42 % instead of +15 %, over 90 seconds like +19 % (all sizes +77 %) instead of about 0.
- **Repeating your own hit goes with much better results.** Posts like the hit do 61 % better than the account's other posts after the hit; after ordinary posts the same likeness is worth -8 %. Extra +75 % (95 %: +62 to +90 %), same in both halves. Passes.

**Attempts to break it (P66b, chosen after seeing the result).** Compared inside one and the same hit, so account and moment are equal: +69 % (+59 to +79 %), 3,680 hits of 841 accounts. Without posts of the first 48 hours, without near-copies, without the same sound, all three together and place in the row removed: still +48 % (+38 to +60 %). Accounts above 100,000 followers: +68 %. The more alike, the better, step by step. A similar follow-up is again 5 times the old normal in 27.3 % of cases, a different one in 14.9 %. **Only 22 % of hits get a similar follow-up among the next ten posts.**
**Limits.** Not proof of cause: an account may repeat what it already feels is working. "Similar" means shared unusual words and tags, not the same look. TikTok, English, 2024 to 2025, accounts chosen by the data's authors. A seller of YouTube tools found the same direction in 390 breakouts, so the direction is not new; the control inside one hit and the size may be.
The second download (Shofo, 50,000 posts with speech as text) has few posts per account and mostly empty speech text in the rows looked at: not used.

## 3. What is known about the "why"
- Outlier finders (Sandcastles, Virlo and others) rank posts against the account's normal and let a language model describe hook and structure. No independent test of whether these explanations are right was found.
- People leave at the start or stay: 5-second survival and watch depth go together at 0.93 (90,000 Snapchat videos, Li et al. 2024) and 0.83 (10,000 TikToks, an agency's own data).
- An AI speaker in 384 paid Facebook ads: 25 % more plays, but 13 % less reach and 38 % fewer clicks than a human one; saying it is AI changed nothing measurable (Meta's own delivery, not a clean random split; not the owner's own face). So count messages and clicks, not only views.
- **So an explanation has to be tested, not written.** We can: one body, several openings, each a finished video for a few minutes of extra work.

## 4. Where the numbers can come from (official pages read 2026-12-27)
| Source | Gives | Catch |
|---|---|---|
| Instagram, own account | views, average watch time, **share who skip in the first 3 s**, saves, shares; up to 48 h late | owner must connect a business or creator account; no curve |
| Instagram, posting | **trial reels, shown to non-followers only**; a switch that marks the video as AI | from 200 followers (third-party source) |
| Instagram, other business accounts | views, likes, comments by name (Business Discovery) | needs a Facebook login; good for "hits in your trade" |
| TikTok, own account | through the simple API only views, likes, comments, shares | watch time needs an approved business app, or the owner's export |
| TikTok, research access | public data | universities and non-profits only |
Two openings need roughly 380 views each to show a 10-point gap in skipping, 770 for 7 points, over 4,000 for 3 points.

## 5. The market, and the gap
| | Paid (HeyGen and similar) | Free rival (Duix-Avatar) | Ours |
|---|---|---|---|
| Price | about 29 to 39 dollars a month, own face on the best model about 2.32 dollars a minute (comparison sites) | free | free |
| Needs | nothing | Docker, over 100 GB free, RTX 4070, 32 GB memory (its own page) | about 4 GB of models, under 5 GB graphics memory; NVIDIA card only so far |
| Finished post with pictures and captions | partly | no | yes |
| Several openings of one video | by hand, paid each time | no | yes |
| Learns from the account's results | not found | no | first version now |
A survey by HeyGen among its own users: about 72 % had filmed a business video and not posted it. The user to build for has the knowledge and not the nerve or time.

**Promise to build around:** "Your face, your voice, on your own computer. It makes the post, tests the opening, and tells you what to make next."

## 6. What stands between us and a product, in order
1. **Licence blocker.** The lip step finds the face with InsightFace's `buffalo_l`, whose weights are for non-commercial research only. LatentSync 1.6 (OpenRAIL++) and Qwen3-TTS (Apache 2.0) are fine. Replace it with a free face finder (MediaPipe's, licence of the bundle to be checked) and show that lips do not get worse.
2. **One program to install.** Today three Python environments and paths of this laptop. Needed: one installer, a check of the card, models fetched with a progress bar.
3. **First video without a script:** record 30 s, name the business, choose one of three ideas, wait about 13 minutes with something to look at.
4. **Connect Instagram:** post three openings as trial reels, read skipping after two days, keep the best, suggest the next video.
5. AI label on by default: Instagram's rule, and the EU's duty to disclose in force since 2 August 2026 (secondary sources).

## 7. Built now: `harness/product/social/learn.py`
Reads a table of the account's posts. Finds hits against the account's own normal, names hits without a follow-up, and names a winning opening only when the difference is larger than chance; otherwise it says how many views are missing. Tried on a made-up table (right in all three cases) and on 300 real accounts from the data: 246 had a hit, 232 had one never followed up.
