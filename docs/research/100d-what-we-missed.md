# 100d. What we missed about content (red team)

29 December 2026. Part 4 of 5. The job: find our blind spots before the owner has to point at them.
Scope as corrected today: **a tool for any video a person wants to post with their own face and voice.** Local business is one use of many.

**Marks.** DATA = counted by somebody, method known. CASE = one person's story. OPINION = advice. VENDOR = from somebody who sells something here. "Search only" = I saw a search summary, not the page. "Our data" = the TikTok set of doc 69 (380,502 English posts, 2,909 accounts in the largest cut, 2024-25). It sees the caption and the text on screen, **not the speech or the picture**, and it shows what goes together, not what causes what.

## The short version

1. **We never let the world judge.** Our results sheet has 44 rows (many are versions of the same video) and not one has a posting date or a view.
2. **The tool can only make one kind of post:** a true story with a lesson. No opinion, reaction, tip, joke or announcement.
3. **Each kind of post earns something different.** News brings views, jokes get shared, opinions get comments, tips get saved. We never ask which of these the person wants.
4. **"Hyper-local" is one case of a bigger rule we missed: talk to a circle of people who recognise themselves.** A street is a circle. So are a club's fans, night-shift nurses and people who crochet.
5. **The local point was already in three of our own docs** and nobody acted on it. Eleven more findings are lying there in the same way.

---

## 1. The 15 biggest blind spots

Score = effect (1-5) x how sure (1-5) / work (1-5). **The three grades are my judgement, not a measurement.** Close scores are ties.

| # | Blind spot | E | S | W | Score | Build or test |
|---|---|---|---|---|---|---|
| 1 | **Nothing was ever posted and measured.** One person's taste decides everything. | 5 | 5 | 2 | 12.5 | Post 10 videos of 5 different kinds. Fill in the sheet after 3 days. Until then, call no rule "proven". |
| 2 | **Only one kind of post is possible.** `write.py` says "ONE true story ... Not a list of facts". | 5 | 4 | 2 | 10 | A `kind` field: story, opinion, reaction, tip, joke, announcement. Each gets its own short rules (section 2). |
| 3 | **We never ask what the post is for.** | 3 | 3 | 1 | 9 | One question: "New people, talk in the comments, something to keep, or customers?" It picks the kind. |
| 4 | **Real comments and questions are not used.** +25 % views in doc 99. | 3 | 3 | 1 | 9 | A "somebody asked me" start: paste the comment, it appears on screen, the person answers and takes a side. |
| 5 | **No humour, and nobody else in the story.** Jokes +16 % views in our trades; a wife, dad, boss or dog +13 % in all small accounts. | 3 | 3 | 1 | 9 | Ask "who else was there, and what did they say?" Let a script be funny without a lesson at the end. |
| 6 | **We tested on houses only.** Every video since v12 (27 December) is about houses. | 4 | 4 | 2 | 8 | Make one of each: sport opinion, news reaction, hobby, career, lesson, joke, announcement. Show them to people who follow that subject. |
| 7 | **The circle.** The rule "one thing only people from there know" exists for places only. | 4 | 2 | 1 | 8 | Ask "who would say *that's so us*?" Demand one insider detail for every kind of post. |
| 8 | **No learning from results.** Following your own hit is our strongest number (+48 to +75 %), and the connector never does it. | 5 | 3 | 2 | 7.5 | `save_result` from a screenshot, then offer "make the next one like your best one". Needs number 1 first. |
| 9 | **The viewer never learns who is talking.** 0 of 12 videos show a name, a job or a place. | 3 | 2 | 1 | 6 | A small line in the first seconds: name, and why listen. Written, not spoken. |
| 10 | **The person cannot bring their own pictures.** The connector only finds free library photos. | 4 | 3 | 2 | 6 | Accept their photo, clip or screenshot. Hobby, music, news and sport posts need it. |
| 11 | **Same clip, jacket and sky in 12 of 12.** | 4 | 3 | 2 | 6 | Store several clips per person. After five videos ask for one more, somewhere else. Never demand it. |
| 12 | **The person's own words get tidied away.** Posts that used an AI title as it came did worse; heavily rewritten ones did better (doc 99). | 4 | 3 | 2 | 6 | Let them talk for a minute, keep their odd phrases, show which lines are theirs, one tap to change a line. |
| 13 | **No repeatable format with a name.** Practitioners agree on this more than on anything else. | 3 | 2 | 1 | 6 | After a good post offer: "make this a series?" Keep name, colour and opening the same, change the content. |
| 14 | **Post text is not written to be found, and only for some apps.** Facebook and LinkedIn are missing. | 2 | 2 | 1 | 4 | Put the words people search for in speech, screen text and post text. Ask where they post. |
| 15 | **Too slow a path for news.** Nothing notices that something happened. | 3 | 2 | 2 | 3 | "React to this": paste a link or screenshot, script at once. Do not build a news watcher yet. |

**If only three things get done:** post real videos (1), add kinds of post with the goal question (2 and 3), accept own pictures (10). Number 10 comes before better scores because four kinds of post hardly work without it.

**Number 8 has the biggest number but not the first place.** It is a correlation, and there are no results to learn from until something is posted.

---

## 2. What each kind of post needs

### What each kind brings (our data, new count)

A post with the tag or words of a kind, against **the same account's other posts in the same month**. Rules were written before the count. Bold = passed.

| Kind | Views | Saves | Shares | Comments |
|---|---|---|---|---|
| Opinion, hot take, rant | 0 % | +1 % | +2 % | **+37 %** |
| Story ("storytime", true story) | +2 % | -2 % | +3 % | **+19 %** |
| Sport | +4 % | -7 % | -5 % | -8 % |
| News and celebrities | **+13 %** | +4 % | **+11 %** | **+13 %** |
| Hobby | -4 % | +10 % (just missed) | +5 % | +5 % |
| Career | 0 % | +1 % | -3 % | 0 % |
| Teaching | +5 % | **+14 %** | +3 % | +1 % |
| Humour | +8 % | -4 % | **+28 %** | -2 % |
| Music | -3 % | **+10 %** (weak) | +3 % | +4 % |
| Announcement | 0 % | -2 % | +5 % | +4 % |

Three lessons:
- **"Always a story" is not backed by views.** Stories got comments, not reach.
- **Announcing something brings nothing extra by itself.** Doc 99 found the same for congratulations.
- **Only news passed on views; jokes had by far the largest gain in shares.** For reach, those are the two to try first.

Weak points: a tag is a rough sign of a kind. I tested 40 numbers and corrected for ten per column; music would fail a stricter correction. Tagged posts may differ in other ways too.

### What the tool must do differently

The settings are **my proposals**. Where evidence exists it is in the last column. For "how much face" I found no test per kind.

| Kind | Ask | Open with | Pictures | Length, face | Tone | Evidence |
|---|---|---|---|---|---|---|
| **Opinion** | "What do most people get wrong here? What would they answer you?" | The claim itself, no run-up | Almost none; the thing criticised | 15-30 s, mostly face | Sure, not shouting; the other side gets one fair line | Comments +37 %. A sport creator says niche views work with logic behind them; another says angry takes made fights, not followers ([Awful Announcing](https://awfulannouncing.com/tiktok/sports-tiktok-creators-weigh-in-pros-cons-future.html), CASE) |
| **Story** | "What happened, who was there, what did they say?" | The odd result | Own photo of it | 25-45 s, half face | Like telling a friend; it may end unsolved | Comments +19 %; doc 99, finding 1 |
| **Sport** | "Which team, which moment, what is your verdict?" | The verdict | Score, line-up or tactic drawing. **No match footage** without rights | 10-20 s, mostly face | A fan, not a newsreader | No gain in our data. Under 15 s best at [Virlo](https://virlo.ai/data/how-long-should-a-tiktok-be) (DATA/VENDOR) |
| **News reaction** | "Paste it. What do you think, and what does it change for your people?" | What changed, in one line | The headline above the face, source named | 15-30 s, half face | Calm; say what is not known yet | Views +13 %. Virlo: 15-30 s best. A creator says topics fade within hours (CASE, same article) |
| **Hobby** | "What did you make or find? What went wrong?" | The finished thing or the failure | **Their own photos or clips; without them, do not make it** | 15-45 s, little face | Enthusiast to enthusiast, jargon allowed | Saves +10 %, just missed |
| **Career** | "What did you learn the hard way? Who should not make that mistake?" | The mistake or the number | Few words on screen | 10-30 s, mostly face | Honest, no bragging | Under 15 s: +15 % inside career accounts (ours, passed) and 1.86x at Virlo |
| **Teaching** | "What can they do after this that they can't now?" | The result, or the common error | Drawings step by step | 20-60 s, **less face** | Patient, one thing only | Saves +14 %. Reviews of lesson videos: a visible teacher raises motivation, not learning (DATA, search only) |
| **Humour** | "What was funny? Say it exactly as you told it." | Straight into the scene | One, for the punchline | 8-20 s, mostly face | Dry; **stop on the joke**, no lesson, no request | Shares +28 %; over 60 s -11 % (not passed) |
| **Music** | "What is the song about, and which 10 seconds?" | The line's story, then the real recording | Own clip playing, cover, lyrics | 15-30 s, half face | Personal | Guides say: tell the story behind it, announce once ([Syntax](https://syntaxcreative.com/academy/tiktok-for-musicians/), OPINION/VENDOR) |
| **Announcement** | "What does it change for them, and what nearly stopped it?" | What changes for the viewer, never "proud to announce" | Own picture, date in large type | 10-20 s, half face | Short and glad | No gain in anything |

### Four limits we must say out loud

- **Music:** use the real recording. Never let the cloned voice and lip tool pretend to sing. We have not tested singing at all.
- **News:** TikTok keeps unverified claims about crises out of its main feed, and also reused material with nothing new added ([rules](https://www.tiktok.com/community-guidelines/en/integrity-authenticity/)). So: name the source, add an own view, and refuse breaking disasters.
- **Humour:** nobody has checked whether our voice can land a joke. Timing is the joke. Test it before offering it. People rated jokes lower when told they came from AI (DATA, search only).
- **Very personal messages** (apology, grief, thanks): experiments found that people think less of the sender when they know AI wrote it (DATA, search only). The tool should say: "film this one yourself".

---

## 3. Found by us, never used

### The local point: written down, then ignored

| Where | What it says | What happened |
|---|---|---|
| `81-storytelling.md:56` (28 Dec) | Roomvu ranks neighbourhoods second, listings last | Noted as "without numbers" and dropped |
| `81-storytelling.md:57` | "one street then and now" listed as a test | Never run |
| `93b-rival-flows.md:32` | A HeyGen agent posts daily about the **local** market and news | We took "repeat one theme" from it and missed "local" |
| `99-what-people-want-by-customer.md:77` | Shape 6: "This just changed, here" | Not built |
| `99-...:62` | A grant with its exact place: 78,151 views against 881 | Filed under money, not place |

The rule reached the code only in commit `4348f73`, after the owner said it. The cause was not missing research. **Nobody goes through a finished doc and turns each finding into "build", "test" or "drop".** That habit is the real fix.

**A warning, though:** in our data, writing a place name in the text does not bring more views (state or big city +3 %; words like "neighbourhood" -3 %, and -17 % in our trades, none passed). Shares rise a little (+9 %, under our bar). So local decides **who** watches, not **how many**. Do not promise reach from it.

### Eleven others

| Finding | Where | State today |
|---|---|---|
| Follow your own hit: +61 %, extra +75 %, strictest +48 % | `69-...:29`, `:31`; `93d-...:7` | `social/learn.py` exists; the connector never calls it |
| Ask for a screenshot of the numbers; `save_result` | `93e-posting.md:92`, `:107` | Not built |
| Answer a real comment, +25 % views | `99-...:19-20` | No trace in `server.py` or `write.py` |
| First question "More people, or more customers?" | `99-...:109` | Not built |
| Six shapes, never the same twice running | `99-...:70-77`, `:245` | Not built |
| Eight starter recipes | `93d-like-this-one.md:124` | Not built |
| Tips get saved, +16 to +22 % | `99-...:37-38` | Impossible: the rules forbid lists |
| Ten videos built the same way are a template; make 3-5 layouts | `92-...:27`, `:32` | One check that prints a warning, no layouts |
| One colour per person or series | `80-change-the-look.md:11` | Open |
| Facebook: 71 % of Americans aged 50-64 use it, TikTok 31 % | `93g-the-judge.md:51` | Still absent |
| Small "made with AI" text in the first seconds | `93e-posting.md:79` | Only in the post text and as an invisible mark |

And the one that matters most: **talk to five real people** (`95-why-people-want-this.md:43`) and **five cheap experiments** (`99-...:253-263`), two of which need no posting. None has been run. Doc 99 also notes that our checker rejected all six of its own human-sounding scripts (`99-...:213`). Some rules have been loosened since; I did not run the six again.

---

## 4. What good practitioners do

Most of what I could open is from estate agents, a leftover of the old scope. The general coaches are marked with *.

### Several say it independently

| Habit | Who | Do we? |
|---|---|---|
| **A repeatable format, often with a name** | [Lynley Ciorobea](https://www.floridarealtors.org/magazine/magazine-articles/2026/10/stop-posting-listings-start-telling-local-stories) (street quiz), [Pat Flynn*](https://www.socialmediaexaminer.com/how-to-create-a-short-form-video-series/) (same jingle and closing line), [Brendan Kane*](https://www.socialmediaexaminer.com/viral-short-form-video-formats-for-2025/) (format before idea), [Sprout*](https://sproutsocial.com/insights/social-media-content-series/) survey | No |
| **One narrow audience** | Ciorobea; [Alyssa Curnutt](https://nowbam.com/?p=166667) (mothers in one town, search only) | Half: the rule is there, the insider detail is for places only |
| **Own life, own moments** | [Glennda Baker](https://www.nar.realtor/magazine/real-estate-news/technology/how-this-agent-is-making-six-figures-on-tiktok), [Curnutt](https://nowbam.com/?p=160579) | In the rules since today, never yet in a video |
| **Follower questions become topics** | Baker; Ciorobea talks to new followers by message | No |
| **Other people in the picture** | Ciorobea's residents, Sprout's recurring cast* | No |
| **A signature you recognise** | Baker (star clothes, catchphrase), Flynn (running joke)* | Only by accident: the same jacket |
| **Keep going** | Ciorobea, Flynn* (a few hundred views until about day 21), Baker | No reminder, no next idea |
| **Do not sell in the video** | Ciorobea, Curnutt (about 80 % local life, 20 % houses) | Mostly yes |

**Results they report themselves (CASE, not checked):** Ciorobea, nearly 300,000 views on a video about a shopping centre being sold. Baker, 122 to 565,000 followers in a year. Flynn, a million views on one day after a month of almost nothing.

**One person's opinion only:** a cut every two seconds (Curnutt), a 60-day trial (Flynn), 220 formats (Kane, who sells this). Do not build rules on these.

**Our data against the coaches:** writing "part 3" or "day 12" goes with **-10 % views**, just under our bar. So a series is for being recognised and for easy ideas. It is not a proven way to more views.

**News creators.** The Reuters Institute sorts them into comment, reporting, explaining and specialist knowledge, plus humour and lifestyle. Comment is named most often, and reporting is where single people matter least ([report](https://reutersinstitute.politics.ox.ac.uk/news-creators-influencers/2025/mapping-news-creators-and-influencers-social-and-video-networks), DATA from surveys in 24 countries). **So our users should comment and explain, not report.**

**Controversy.** Take a side on the subject, never against a named person or the viewer. A joke about overcharging cost a car salesman his job (`99-...:88`).

### Spanish speakers

- An agency in Alicante says videos with its founders do better and bring visits, not direct sales; a rival says about 7 in 10 claims that visitors bring from social media are wrong ([El Español](https://www.elespanol.com/alacant/economia/20260127/redes-sociales-ganan-protagonismo-sector-inmobiliario-expertos-advierten-gurus-trt/1003744098070_0.html), CASE).
- An architect shows common renovation mistakes and gets better-fitting clients ([Vozpópuli](https://www.vozpopuli.com/economia/inmobiliario/el-negocio-inmobiliario-inunda-las-redes-agentes-reformistas-arquitectos-e-inversores-son-los-nuevos-influencers.html), CASE).
- TikTok's Spanish guide says to name the neighbourhood in speech and text and show landmarks ([guide](https://ads.tiktok.com/business/es/guides/real-estate-advertising-guide), VENDOR).
- **Gap in my work:** I found no Spanish short-video coach's own material worth citing.

---

## 5. What the products do

| Product | How it picks the topic | How local | Price seen | Praise and complaints |
|---|---|---|---|---|
| [HeyGen](https://www.heygen.com/en-au/real-estate) | You choose a format, you write | One version per neighbourhood; research by postcode is claimed in a search summary, not on the pages I opened | Free 3 a month, then $29 (doc 95) | Praised in general; price is the main complaint (search only) |
| [Roomvu](https://www.roomvu.com/) | It picks, you approve or it posts | By city; how it chooses is not explained | Not shown | Trustpilot: 553 reviews, 88 % five stars; repetitive posts and renewals criticised |
| [Coffee & Contracts](https://theclose.com/coffee-and-contracts-review/) | Monthly calendar and scripts | None described | $54-74 a month | No numbers, no posting (one review) |
| AutoReel | Your listing | The house only | About $59 a month (search only, sources differ) | Good reviews; no topics |
| Argil | You write | None | $39-499 a month (search only) | Price and plan changes |
| Captions | Not found | None found | About $25 a month for the own twin (search only) | App Store 4.7, Trustpilot 1.5: the ratings contradict each other |
| Higgsfield | Ready-made camera effects | None found | Not confirmed | Trustpilot about 4.0; billing and lost credits (search only, partly from rivals) |
| Canva | You choose a template | None | Sources differ | Sources disagree on whether it has talking faces |
| Metricool | Assistant suggests ideas, reads your numbers | None found | Free, then about €14-16 a month | Not a video maker |
| MoneyPrinterTurbo | You type a topic | None | Free | Pictures that don't fit (docs 66, 92) |

OpusClip: I found nothing new beyond docs 93b and 93d. No Spanish tool for local topics turned up.

**What I saw nobody do well, together in one tool:**
1. Ask for **your** moment or opinion instead of handing out topics.
2. Remember what worked **for you** and build the next one on it.
3. Know what the post is for, and choose the kind from that.
4. Be free, with one line changed at no cost.

The first three are open to us and need little computing. This is "not seen", not "does not exist": I read pages, I did not use the products.

---

## 6. Attack on our own assumptions

Worst first.

| We assume | Verdict | Why |
|---|---|---|
| **One person's taste is a good test** | **Hurts most** | 44 rows in the sheet, no views recorded. We have polished lips and never learned whether a stranger stays. |
| **Always a story with a lesson** | **Hurts a lot** | Rules out most of what people post. Stories get comments, not extra views. |
| **Houses stand for everything** | **Hurts a lot** | Not every video ever: v5 and v9 are about rockets, v10 and v11 about famous buildings, and early ones about AI. **But all since v12 are.** One Chicago study carries 4 of the 12 I checked, the Spanish one included. We do not know whether the tool works for any other subject. |
| **Same clip, clothes and background** | **Hurts from about the third video** | 12 of 12: bare tree, blue sky, brick flats, dark jacket. I found **no test** of this for normal posts. The risk is real but unmeasured, and YouTube does not pay for videos that look stamped from a template (doc 92). |
| **Outdoor background fits all** | Hurts | The person speaks about Chicago or Seattle in front of a place that is clearly elsewhere. For opinion it does not matter. For local, hobby or music posts it does. |
| **No name, job or place in the picture** | Probably hurts | A stranger cannot tell why to listen. But *writing* "as a realtor..." went with -21 % views (not passed, 43 accounts) and +39 % comments. So keep it small, and not as the opening. |
| **Drawings on coloured cards** | Hurts outside teaching | Good for numbers and steps. Wrong for sport, hobby and music, where people want the real thing. |
| **One video at a time** | Hurts the habit | Baker records 30 or more in one day. But Kane advises one at a time, so this is open; a next idea waiting is the safer part. |
| **AI voice** | Open | Good enough for calm talk. Not tested for jokes, anger or singing. |
| **English first** | Fine for tests, wrong for the user | The two Spanish videos I checked retell American stories. Translating words is not translating the subject. |
| **No trending sound** | Small | Posts with an own sound did slightly **better** (+5 %; +19 % for sport accounts, passed). |
| **20-30 seconds** | Small for reach, real for content | Same account, same month: 30-60 s 0 %, over 60 s -1 %, under 15 s +6 %. Studies that praise long videos compare different accounts ([Socialinsider](https://www.socialinsider.io/blog/how-long-are-tiktok-videos/), [Buffer](https://buffer.com/resources/longer-tiktoks-get-more-views-data/)). Let the kind of post decide. |
| **Half the video is face** | Fine as a start | Nothing found per kind. More face for opinion and jokes, less for teaching and hobby. |

### After ten videos by the same person, a follower would notice

This is my reading of 12 finished videos, not a survey.
1. The same jacket and sky every day, as if they never went home.
2. They never talk about themself, only about strangers in America.
3. They are never funny, angry or wrong.
4. I still don't know who they are or what they do.
5. It always ends the same way: a lesson, then "send this to..." (7 of 12).
6. They never answer anybody.

**Points 2 to 6 cost no computing at all.** They are writing rules and one line of text.

---

## 7. How sure this is

**Checked by me:** every file and line above; the results sheet; 8 pictures from each of 12 videos; the counts. Scripts and output: `ai-video-work/social/p100d/` (`blind.py`, `kinds.py`, `blind.txt`, `kinds.txt`). `kinds.py` stopped with an error on its first run, after showing two groups; I repaired it and added the table of section 2, with its rules written before that part ran.

**Weak points:**
- The wide scope arrived late. Evidence for hobby, career, humour, music and announcements is thin, and the settings in section 2 are proposals.
- Opinion, story, news and announcement had too few specialised accounts (1 to 12) to test length inside them.
- Practitioner results are what people say about themselves. Many sell training.
- Refused or unreadable, and not worked around: Inman, Capterra, Search Engine Land, Fast Company, University of Michigan, Nature and the teaching reviews. What I say from those is from search summaries only.
- Virlo's length table compares different accounts and leans towards videos that already do well.
- Nobody outside the project has been asked anything. **This document cannot replace number 1 on its own list.**
