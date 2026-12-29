# "Make me one like this": borrow the build, never the words (2026-12-29)

Marks: **[R]** page or paper read directly (web pages through a reading tool, so check exact wording before quoting), **[S]** search result only, **[O]** our own earlier study, **[G]** guess or judgement. Not legal advice.

## In short
1. **A pasted link alone cannot do it within the rules.** No official route gives us the words of somebody else's video. So: paste the link, watch it in the official player, and **say in 20 seconds what happens**. We then never hold the original's words.
2. **The best video to copy is your own last hit.** Posts like an account's own hit did far better (+75 % extra, doc 69 [O]); borrowing a hot phrase, sound or tag from others gave 5 to 7 % and failed our rule (doc 70 [O]). Offer "one of mine" first.
3. A recipe is a short form filled from fixed lists: opening, what is held back, beats with seconds, turns, payoff, shots, ending. No free text from the source.
4. Loose structure is free to use; a detailed, original format can be protected. Spain's Supreme Court confirmed that for one TV game in May 2026.
5. **No test was found that borrowing a post's structure brings more viewers.** Say "a tried build", never "this will go viral".

## 1. What is a reusable structure?
| Part | Evidence that it matters | How sure |
|---|---|---|
| Templates in general | Experiment with print ads: people trained in a template had ideas rated 4.02 against 2.80 of 5 for creativity (one of three products; the others agree). Next-day recall 28.5 % against 14.8 % (54 people) ([Goldenberg 1999](https://business.columbia.edu/sites/default/files-efs/pubfiles/3384/fundamental.pdf)) [R] | medium: a real experiment, but not video and not views |
| Familiar platform formats | 941 science TikToks of 91 accounts: +51 % views a day, +25 % shares ([Oregon thesis 2025](https://scholarsbank.uoregon.edu//bitstreams/088eb9ba-85fb-41a9-a039-89ed688295c2/download)) [R]. "Format" there includes green screen, stitch and lip-sync | weak to medium: correlation |
| First seconds | Staying past 5 s goes with watching on (0.93 and 0.83, doc 69) [O] | strong link, cause unknown |
| Type of opening | A clip-tool seller: showing a project or product about 2 times the views of the lowest type; "let me tell you about the time" lowest ([OpusClip](https://www.opus.pro/blog/anatomy-of-a-viral-tiktok-2026)) [R] | weak: seller's data, accounts mixed |
| Something held back, then answered | Suspense and headline experiments (doc 81) [O] | medium, not on short video |
| Turns ("but", "so") | Films, TV, novels (doc 81) [O] | medium, correlation |
| Shots and text | Viral TikToks: far shots 1 % against 17 %, text 67 % against 30 % ([Ling 2021](https://ar5iv.labs.arxiv.org/html/2111.02452)) [R]. Our data: text +15 % inside one account [O] | weak to medium; no support for exact cut timing |
| One perfect story shape | Following it did not predict popularity (doc 81) [O] | evidence against |
| Choice of words | 17 of 18 wording and length features failed (doc 69) [O] | so copying words would not even help |

**Against us:** in Ling's data 90 % of viral videos came from accounts above 10,000 followers, against 24 % of the others. Much of a "viral recipe" is the account. No retention curves by structure were found.

### Tools that do this
| Tool | How | What users say |
|---|---|---|
| [Sandcastles](https://www.sandcastles.ai/) [R] | database of outliers, hook templates, transcripts; from $39 a month | no independent reviews found |
| [TikTok Symphony Agent](https://ads.tiktok.com/business/tr/blog/symphony-agent) [R] | template, top ad or uploaded video, then report, storyboard, video; up to 3 versions | none found |
| [Creatify Ads Clone](https://help.creatify.ai/en/articles/15049358-ads-clone) [R] | TikTok or Instagram link, upload or ad library; takes hooks, pacing, caption places | promises no results itself; review page refused our reader |
| [Media.io](https://www.media.io/ai/viral-studio/recreate-tiktok-video) [R] | link, trend or upload; warns against word-for-word or frame-for-frame | none found |
| Poppy AI | board for references and scripts | Trustpilot mostly good, some [AppSumo buyers](https://appsumo.com/products/poppy-ai/reviews/useful-concept-but-the-real-cost-is-hid-385047/) angry about extra cost [S] |
| [Script map by hand](https://postigniter.com/blog/tiktok-script-generator-transcript-extractor-the-2026-workflow-for-repurposing-viral-videos) [R] | labels each line: hook, context, proof, pivot, request | advises against copying very big accounts |

OpusClip, Kapwing, vidIQ and Captions: no feature found that turns someone else's post into a structure (one search each at most, so not proof). None of the pages says how it gets the video from a link. "Others do it" does not make it allowed.

## 2. The recipe format
```json
{"id": "small_fix_big_effect", "version": 1,
 "source": {"kind": "retold", "link": "optional", "date": "2026-12-29",
            "views": null, "own_normal": null, "strength": "one post"},
 "length_s": 26, "words": [62, 80],
 "opening": {"type": "odd_result", "max_s": 4, "show": "face"},
 "held_back": {"what": "cause", "asked_by_s": 4, "answered_s": [15, 19]},
 "beats": [
  {"job": "odd_result", "s": [0, 4],   "show": "face"},
  {"job": "proof",      "s": [4, 9],   "show": "picture"},
  {"job": "failed_try", "s": [9, 15],  "show": "face",    "turn": "but"},
  {"job": "answer",     "s": [15, 19], "show": "picture", "turn": "then"},
  {"job": "new_result", "s": [19, 22], "show": "face"},
  {"job": "viewer_use", "s": [22, 26], "show": "face"}],
 "shots": {"count": [6, 10], "face_share": [0.4, 0.7], "pictures": [2, 4]},
 "ending": {"type": "check_yours", "requests": 1},
 "needs": ["one odd result", "what caused it", "what the viewer can check"]}
```
**In plain words:** start with an odd result, prove it, hold back the cause, answer at about two thirds, end with something the viewer can check. `needs` becomes the questions we ask the user.

**Fixed lists** (first set [G]):
- opening: odd_result, warning, object, comparison, question, scene, admission, early_sign
- held_back: cause, fix, name, difference, outcome, nothing
- job: the opening types plus proof, failed_try, reason, step, answer, new_result, limit, viewer_use
- ending: check_yours, send_to_someone, ask_us, visit

Everything else is a number. At most 8 beats. Anything that fits no list is dropped; that is a safety feature, because what fits no list is often the original part.
**Testable:** (a) two readings of the same video must agree on opening, held_back and ending at least 8 times of 10; (b) the finished video is read again and must give the ordered recipe, with the answer within 2 s.
**Fit with today's code:** `write.py` already demands 3 openings, 45 to 78 words in the body, 2 to 4 pictures and the face last. The recipe is extra text for its prompt plus one check. One change: the ban on "I sold" and "my client" should be lifted when the user's own notes say it.

## 3. Handing over the example
| Way | Really gives | Allowed? |
|---|---|---|
| YouTube link, official API | captions only with [permission to edit the video](https://developers.google.com/youtube/v3/docs/captions/download) [R]; public view counts | No [scraping, storing videos or separating the sound](https://developers.google.com/youtube/terms/developer-policies) [R]. The [guide](https://developers.google.com/youtube/terms/developer-policies-guide) [R] accepts simple sums but not own channel "scores"; since June 2026 extra measures need an approved audit. So no automatic outlier score here |
| TikTok link, oEmbed | a [player](https://developers.tiktok.com/doc/embed-videos); the example answer has no words and no views [R] | yes, for showing. The [terms](https://www.tiktok.com/legal/page/eea/terms-of-service/en) ban taking out data or content with unapproved automated tools [R] |
| TikTok Display API | [own videos only](https://developers.tiktok.com/doc/tiktok-api-v2-video-query), with views, no words [R] | yes, good for "one of mine" |
| TikTok Research API | public data | [non-commercial research only](https://developers.tiktok.com/products/research-api/) [R]: not us |
| Instagram link, oEmbed | embed code; [author and picture removed](https://developers.facebook.com/documentation/development/features-reference/oembed-read) in 2025; needs review by Meta [R] | [show only](https://developers.facebook.com/docs/instagram-platform/oembed): no extracting, no analysis [R]. We just open the post in the browser |
| Instagram Business Discovery | [views and likes](https://developers.facebook.com/docs/instagram-platform/instagram-api-with-facebook-login/business-discovery) of other business accounts, no words mentioned [R] | yes, with login; best source for "against its own normal" |
| Reading Instagram pages by program | everything | [no](https://developers.facebook.com/documentation/development/terms-and-policies/automated-data-collection), without written permission [R] |
| Share button on the phone | only the link, usually | a web app can receive it [on Android when installed](https://developer.chrome.com/docs/capabilities/web-apis/web-share-target) [R]; not on iPhone [S]. Later |
| Screen recording | words and pictures | grey: TikTok's terms do not mention it [R]; Spain's private copy covers only [private, non-business use](https://www.boe.es/buscar/act.php?id=BOE-A-1996-8930) [R]. **Not in version 1** |
| Pasted words | the words, no pictures | user's act; we compare, then delete. Optional |
| **Saying what happens** | order, idea, ending | safest; loses exact seconds, which have no proven value anyway |

A possible later door: Spain allows copies for [text and data mining](https://papelea.com/es/leyes/real-decreto-ley-24-2021/libro-cuarto_titulo-ii) of lawfully reached works, business included, unless the owner has reserved it [R, private copy of the law]. Whether TikTok's ban on tools counts as such a reservation is for a lawyer.

## 4. User flow, three steps
1. **Pick.** "One of mine that worked", "Paste a link", or one of 8 starters.
2. **Tell.** The post plays in its own player. Hold the button: "What happens in it? How does it start, what do they keep back, how does it end?" Then up to three questions from `needs`: "What was odd at your place?"
3. **Check and make.** A strip of 6 boxes (odd result, proof, tried, answer, now, your turn) with the user's words in it. One button: Make it.

A line stays visible: "Same build, your story. We use none of their words, pictures or sound." With no facts we ask again; we never invent.

## 5. Law and fairness
- **US:** ideas, methods, short phrases and general layout are not protected ([Copyright Office, Circular 33](https://www.copyright.gov/circs/circ33.pdf)) [R]. The *idea* of revealing magic tricks was free, but in 2013 a TV format claim partly survived because themes, order of events and characters were alike ([overview](https://www.robinskaplan.com/newsroom/insights/in-practice-copyright-infringement-and-reality-tv)) [R].
- **US influencers:** the case about a copied "look" was [dropped in May 2025](https://www.thefashionlaw.com/lawsuit-over-copycat-influencer-aesthetics-comes-to-a-close/) [S]. No ruling, so still open.
- **EU:** the test is whether [creative elements are recognisably taken](https://intellectual-property-helpdesk.ec.europa.eu/news-events/news/cjeu-confirms-utilitarian-objects-are-subject-same-originality-requirements-any-other-work-2025-12-05_en), not the overall impression (December 2025) [R]. Even [11 words](https://en.wikipedia.org/wiki/Infopaq_International_A/S_v_Danske_Dagblades_Forening) can be too many if they are the author's own creation [R, Wikipedia].
- **"It is a homage" does not save a hidden copy:** the EU exception for pastiche needs a dialogue people can recognise and excludes concealed imitation ([press release 50/26](https://curia.europa.eu/site/jcms/p1_1000082378)) [R].
- **Spain:** the Supreme Court [protected "El Rosco"](https://www.poderjudicial.es/cgpj/es/Poder-Judicial/Tribunal-Supremo/Noticias-Judiciales/El-Tribunal-Supremo-confirma-la-sentencia-que-obliga-a-Atresmedia-a-cesar-en-la-emision-del-programa-Pasapalabra-con--El-Rosco-) as a developed, structured format, not a general idea [R]. Imitation is free in business, but unfair if people link it to the other firm, if it exploits their name or effort, or if a rival is [copied systematically to block them](https://www.boe.es/buscar/act.php?id=BOE-A-1991-628) (art. 11) [R].
- **Platforms:** TikTok keeps [reused material with nothing new](https://www.tiktok.com/community-guidelines/en/integrity-authenticity/) out of For You [R]. Instagram asks whether the post would be [practically the same without your part](https://creators.instagram.com/original-content-guidelines/) [R].

### Checker rules (all thresholds [G]; no law gives a safe number of words)
| # | Rule | If broken |
|---|---|---|
| 1 | No 6 equal words in a row with the source; 4 or 5 in a row: warn. Also after translating both into one language | rewrite the line |
| 2 | At most 5 % of three-word groups shared | rewrite |
| 3 | No name, handle, slogan, catchphrase, character or special prop of the source | stop |
| 4 | No picture, frame, sound, music or voice of the source, also not as input for a picture maker | stop |
| 5 | Every number, result and claim is in the user's own notes; "true in their video" is no source | stop, ask |
| 6 | No customer quote or before-and-after unless the user supplies it | stop, ask |
| 7 | Only list values enter the recipe; the writer never sees the source's words | built in |
| 8 | Different topic, or at least two of opening, order, ending and shots changed | warn |
| 9 | At most 2 videos in 30 days after the same other account; none if it is a direct rival nearby | warn, stop |
| 10 | Pasted words are deleted after the check; keep link, recipe and result only | built in |

Rules 1 and 2 need the pasted words. With a spoken retelling they can only compare with the retelling, so say so on screen. Try rule 1 first on scripts that have nothing to do with each other, to see false alarms.

## 6. Did that post really do well?
- **Compare with its own account:** views divided by the middle of the 10 posts before it, all at the same age (at least 7 days). 5 times or more = hit, as in doc 69. Common tools divide by the [average of the first 48 hours](https://www.socialmediaexaminer.com/the-outlier-video-method-using-ai-to-study-what-works-and-create-your-own/) [R]; one earlier hit spoils an average, so use the middle.
- **One hit is weak evidence.** 5.9 % of ordinary posts are hits [O]. If hits fell purely by chance, 70 % of accounts would have at least one in 20 posts (my sum). On Twitter the best models explained [less than half](https://arxiv.org/abs/1602.01013) of the differences in spread [R]. Paid promotion may also be hidden in the count.
- **Labels in the app:** "one post" (default), "hit" (5 times its normal), "repeated" (3 or more hits with the same recipe from at least 2 accounts). Only "repeated" may be called tried.
- We ask nobody to type numbers. Without a login the label stays "one post".

## 7. Eight starter recipes
All examples are **invented**, so no fact in them may be used. All pass the 14 rules in `story.py`. Seconds are targets [G]; F = face, P = picture.

**1. Small fix, big effect.** Odd result F 0-4, proof P 4-9, no-go tries F 9-13, answer P 13-17, now F 17-22, check yours F 22-26.
*Invented:* The quiet table by the window was losing us money. It's the nicest spot in the café. People sat there for hours, but they only bought one coffee. So we tried something small. No sign, no higher price. Then we moved the plug socket, and that was it. Now the laptops sit at the back, but the window's full at lunch. If your best table never pays, check the wall behind it.

**2. Don't do this yet.** Warning F 0-3, why it tempts P 3-6, what goes wrong F 6-11, test step P 11-20, limit F 20-24, send F 24-28.
*Invented:* Please don't repaint a damp wall. It looks great for about a month. But the water's still in there, so the new paint starts to bubble. Then you pay twice. So tape a square of foil to the wall and leave it for two days. If it's wet behind the foil, the wall's damp. If it's wet on the front, though, it's just the air in the room. Know someone with a paint roller in their hand? Send them this wall first.

**3. The object with a secret.** Object F+P 0-3, almost lost F 3-6, find P 6-9, work F 9-14, setback P 14-18, result F 18-21, look at yours F 21-25.
*Invented:* This chair came in with three legs. Its owner wanted it gone. But look underneath, there's a name in pencil. So we didn't throw it out. We made a new leg from an old table, and that took two days. The colour was wrong, though. It needed tea, the kind you drink. Now you can't tell which leg is new. If you've got a broken chair, look underneath before you bin it.

**4. Two that look the same.** Comparison F 0-4, sameness P 4-6, easy choice F 6-9, hidden difference P 9-17, verdict F 17-22, question to ask F 22-26.
*Invented:* Two quotes for the same bathroom, and one's half the price. Same tiles, same shower, same week. So you'd take the cheap one, right? But read the last line. It says waste removal isn't included. Then there's the plumber, who isn't in there either. Add those and the cheap quote's the expensive one. It's not a trick, though. It's just a short list. Before you sign a quote, ask what isn't in it.

**5. The question nobody asks.** Usual question F 0-3, tease F 3-6, not this, not that P 6-12, the question F 12-16, why it decides P 16-21, use it F 21-26.
*Invented:* Everyone asks what a haircut costs. Hardly anyone asks the question that matters. It isn't about the shape, and it isn't about the colour. But it decides if you'll still like it in a month. So here's what we'd ask. How long do you spend on it in the morning? If it's two minutes, then half the photos you've saved won't work. Tell your hairdresser the real number, though. Your haircut depends on it.

**6. Before you open.** Scene P 0-4, problem F 4-8, step P 8-12, wait F 12-15, first try fails P 15-19, second works F 19-24, visit F 24-28. Needs real pictures of the place.
*Invented:* At five in the morning, this bakery already has a problem. The dough's too warm. You can't cool it down fast, but you can slow it. So the next batch gets ice instead of water. Then we wait, and nobody likes waiting. At seven the first tray comes out. It's flat. The second one, though, that's the one with ice. That's the bread you see at eight. If you're up early, come and ask for the morning's second tray.

**7. The honest weak point.** Admission F 0-5, "that's true" F 5-7, what really matters P 7-14, what we do F 14-19, if you skip it P 19-23, fair advice F 23-27.
*Invented:* People say a small shop can't match the big ones on price. That's true, and we won't pretend. But price isn't what goes wrong with a bike. It's the second week, when the cables stretch and the brakes feel soft. So we put that visit in from the start. It takes ten minutes. Skip it, though, and you'll think you bought a bad bike. Wherever you bought yours, ask your shop for the second week check.

**8. The early sign.** Early sign F 0-3, what people do F 3-6, sign one P 6-11, sign two P 11-15, when to act F 15-21, ask someone F 21-25.
*Invented:* Your boiler tells you before it breaks. Most people hear it, but they turn up the radio. It starts with a low rumble, like a kettle. That's often chalk, so it's working harder than it should. Then the pressure drops, and you top it up. Once is fine. Every week isn't, though. That's the one to call about. Know someone with an old boiler? Ask how often they top it up.

## 8. Test plan
**Views cannot decide this for one account.** From our hit rates, the spread of ln(views) inside an account is about 1.0 to 1.2 (my sum). Then a true +50 % needs about 116 posts per version, +100 % about 40, +30 % about 276.

| Step | What | Size | Go on if |
|---|---|---|---|
| A. Is a recipe readable? | two people and the program label the same videos | 20 videos, ours or with permission | 8 of 10 agree on opening, held back, ending |
| B. Do people prefer it? | same facts, same face and voice: borrowed recipe against our normal writer; "which would you keep watching?", order mixed, nobody told | 10 topics, 20 people, one choice per topic = 200 choices (85 independent ones would show 65 against 50 %; they are not independent, so more) | at least 60 % overall and ahead in 8 of 10 topics |
| C. Real posts | pairs of the same topic, order by coin, a week apart; main measure fixed now: average share of the video watched. Second: skips in 3 s, shares | 20 pairs = 40 posts, about 10 weeks at 4 a week; at least 400 views each, 1,000 is better (doc 81) | borrowed wins 15 of 20 (chance alone: 2 %) |
| D. More users | the same with 10 people, 4 pairs each | 40 pairs | 27 of 40 (chance alone: 2 %) |

**What C can see:** if the borrowed one truly wins 80 % of pairs, C notices it 80 % of the time; at 70 % only 42 %. Ten pairs would be too few (38 % even at 80 %). D assumes the pairs are independent; look at each person too.
**Third arm, if there is room:** "like my own last hit". Our data say this should win, so it is the bar to beat.
**Stop:** if B fails, keep the starters as a help against the empty page and make no promise about views.

## 9. Not found, not checked
- No test of borrowed structure in short video, no retention curve per recipe, no independent user reviews of the "clone" functions.
- Instagram's own terms page did not open for the reader; Meta's developer page was used instead.
- Whether posting two versions of one topic hurts either is unknown; hence the week between them.
- Fixed lists, seconds and thresholds are first guesses. The starters have not been spoken, filmed or shown to anyone. Rules 1, 2, 3 and 8 are not built.
