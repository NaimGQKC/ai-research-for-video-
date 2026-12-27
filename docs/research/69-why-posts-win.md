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
