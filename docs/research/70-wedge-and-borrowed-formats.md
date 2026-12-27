# Which market first, and does borrowing other people's formats pay? (2026-12-27, night)
The owner wants an open look, with numbers, at whether business owners on social media are the best first market for what we have: a cheap avatar of a real person. And: an account with little data of its own should learn from others, by reusing a format while it is hot.

## 1. Study P67: borrowing while it is hot (rules written before the run)
**Data** as in doc 69, English, not adverts, all account sizes with 30 or more posts (borrowing happens across accounts, so all are needed as sources).
**What is borrowed**, three kinds, each on its own: a PHRASE (the same four words in a row in caption or on-screen text), a SOUND (same music id, used by two or more accounts), a TOPIC TAG (a hashtag in fewer than 2,000 posts, so not fyp and the like).
**Who counts as hot.** For a post, look only at posts of OTHER accounts with the same phrase, sound or tag, 3 to 9 days earlier. Hot = at least one of them had 5 times its own account's normal by its second day (this could be known at the time). Cold = there were such posts, none a hit.
**Measure.** ln(views on day 7) of the borrower, inside the same account and month, hot minus cold, with the number of earlier posts held constant.
**Rules.** Borrowing pays if the difference is at least 10 %, same direction in both random halves of accounts, p < 0.05/3 in the whole. **Timing** pays only if hot BEFORE beats hot AFTER (the same measure on posts 3 to 9 days LATER, which nobody could have copied from): if both are alike, the topic is good, not the moment. Also reported: borrowing from hits 10 to 30 days old.
Weak point known beforehand: only about 4,500 English-speaking accounts are in the data, so most of what a borrower really copied is invisible. That blurs hot and cold and makes the effect look smaller than it is.

### Results P67 (422,000 posts; `results/p67_*.txt`)
| Borrowed | hot 3-9 days before | hot 3-9 days AFTER (control) | hot 10-30 days before | pass (10 %)? |
|---|---|---|---|---|
| phrase (4 words) | +5 % (3 to 7) | +2 % (0 to 4) | +2 % | no |
| sound | +7 % (5 to 9) | +6 % (4 to 9) | +4 % | no |
| topic tag | +6 % (4 to 7) | +4 % (3 to 6) | +6 % | no |

All three fail the 10 % rule, and the control is almost as large: mostly a good topic, not good timing. **Withdrawn before use:** longer shared lines (8 and 10 words, looked at afterwards) showed +305 % and +575 %, but on 84 and 53 hot posts, with the after-control also up, and driven by one meme and a few accounts; at 6 words it is +6 % (-8 to 22). Not a finding. Limits: about 4,500 accounts; a FORMAT (how it is filmed and built) is not visible in words, sounds or tags, so borrowing a whole format stays untested.

## 2. Which market first
Page for the owner: `docs/pages/first-market.html`. Sizing and robustness: `harness/eval/wedge_sizing.py`, `results/wedge_sizing.txt`.

**Answer: estate agents as the face, sold through offices and small agencies.** Counts: 1,469,127 US association members (HousingWire, Sept 2026) + 530,807 EU property service firms (Eurostat L683, 2024; includes managers) = 2.0 million. At $49 a month: TAM $1.18B, SAM $311M (US, 75 % on social x 48 % AI weekly, independence assumed), SOM $3.1M (1 %, an assumption). All small firms: 70.2 million (SBA 2026 + Eurostat), 26 % of US ones use video marketing (LocaliQ).
**Stops for the others (judgement):** shop adverts and training do not need the buyer's own face; live avatars and full-time creators need what we do not do; for lawyers and insurance/finance no proof of paying was found; coaches fit but are 122,974 worldwide; "any business" is no reachable group.
**How firm:** with random weights on six scored points agents win 95 %; with every score also shaken by up to one point 49 %, coaches 20 %, agencies 12 %. The scores are mine.
**Price:** AI products under $50 a month keep 23 % of revenue a year, $50 to 249 45 %, above $250 70 % (ChartMogul, about 200 companies; not cause). Three years of a $250 customer = 8.7 times a $49 one if that stays constant. 54 % of agents spend at most $250 a month on all software (NAR 2026), hence offices and agencies as payers.
**The finished 26 s video itself (v12, later the same evening):** 13.4 s are pictures, 12.8 s show the face. Laptop: about 14 minutes (put together from several runs) and 1 cent of electricity. Rented server: 5 to 10 cents, including finding the face and a guessed 30 s of starting. Calculated, not measured on a server.

**Server cost, corrected the same evening (the owner did not trust the first number, rightly):** first said $0.16 to $0.29 for 26 s. That charged a server for the laptop's 13 minutes, which are mostly cooling breaks on a slow card. Counting only the real work (395 s on this laptop when cool, for 15 s of face; measured on a 30 s video, the cost follows the seconds of face, not the length) and a faster card: **about $0.04 to $0.09 with 15 s of face, $0.02 to $0.06 with 10 s.** Even a rented card no faster than this laptop costs $0.09. Still calculated, not measured on a server. `harness/eval/server_cost.py`, `results/server_cost.txt`. Words, captions, pictures and cutting need no graphics card. Not in it: starting up, storage, traffic, failed runs. HeyGen own twin about $1.01, Argil about $0.68 for 26 s of avatar, but those are shop prices, not their costs.
**Against:** HeyGen launched a real estate version in August 2026 (Kompozy); 57 % of US consumers trust brand messages less because of AI content (Gartner, summary read only); English only; InsightFace may not be used commercially. YuNet (MIT) is the candidate replacement, not tested.
**Test that could prove it wrong:** ten consenting agents get one video each, then are asked to pay for the next month; 3 or more: go; fewer: coaches.
**Corrected on the way:** "3 % of creators are professional" could not be confirmed; the older Goldman figure of 4 % is used in the sizing.
