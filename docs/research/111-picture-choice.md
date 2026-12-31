# 111 Why the automatic pictures miss

Question: which step makes a bad automatic picture, and does a fix help on sentences it was not tuned on?

## Setup
- `harness/eval/p97_pictures.py`, sentences in `p97_pictures.json`: 16 for finding the fault (dev), 40 for the final comparison (test, 28 English, 12 Spanish, not looked at before).
- The writer's search words are asked once per set and kept, so every arm starts from the same ones.

## Pass rule (written on 31 December 2026, before any fix was run)
Each pick on the test set gets one of: **good** (shows what the sentence is about), **loose** (same world, adds little), **bad** (wrong, ugly, or a stranger's face standing in for the person spoken of). Both arms' picks are rated mixed, without knowing which arm made them. One judge (Claude), who also built the fix: weak. The owner's look at pairs is the real check.

The fix goes into the app only if, on the 40 test sentences:
1. **bad** falls to at most half of today's,
2. **good** rises by at least 8,
3. Spanish (12) is not worse on either,
4. a video's pictures take at most 5 more minutes on the processor alone.

## What the dev set showed (today's app)
| Fault | Seen |
|---|---|
| Candidates never looked at (no small preview inside the file) | 82 of 212 |
| Good photo was there, a worse one was taken | petri dish for sourdough starter; a stranger's black and white face for "my boss"; a gloomy road for a queue |
| Nothing fitting in the library | a boy crying, moments between people, anything about a named person |
| A stranger stands in for the person spoken of | a college player for "he won six championships" (Michael Jordan) |

The photos are PD12M's Wikimedia Commons part: mostly amateur snapshots. Its other parts are museum scans and nature records, so a bigger share of the same list would not help.

## Dev result (16 sentences, one judge, not blind, weak)
| | today | looks at all | + writer chooses | + two rules | rules + writer |
|---|---|---|---|---|---|
| good | 4 | 7 | 5 | 7 | 6 |
| bad | 6 | 6 | 4 | 4 | 4 |
| no photo | 2 | 1 | 5 | 2 | 5 |

The writer as chooser (Qwen3.5 with its picture part, 6 photos per sentence) took fish for a slice of bread and passed over a bike shop, said "none" often, and costs a 672 MB file and minutes on the processor. **Not taken.**

## What goes to the test (fixed before the test set was touched)
1. Of the 8 best candidates by description, those without a small preview are fetched whole, within a time limit.
2. Black and white photos are not taken (mean colour spread under 8 of 255).
3. Photos with a face wider than 3 % of the picture's area are not taken (a stranger standing in for somebody). Only the automatic choice; the person's own search shows everything.

"No photo" counts as neither good nor bad.

## Test result (40 sentences never seen, mixed and rated without the arm, one judge)
| | good | loose | bad | no photo | Spanish (12): good / bad |
|---|---|---|---|---|---|
| today | 17 | 14 | 7 | 2 | 6 / 3 |
| looks at all + two rules | 18 | 15 | 6 | 1 | 6 / 3 |

Both took the same photo for 29 of the 40 sentences. **Fails the pass rule** (bad 7 to 6, not to 3; good +1, not +8). Not put into the app; the code change is kept outside git (`ai-video-work/p97/rejected.patch`).

- The dev set gain did not carry over. The dev set was heavy in people and a named person; the test set is mostly things and places, where today's choice already does fairly well.
- Looking at every candidate (82 of 212 were skipped on dev) sounds like a clear fault but changes little: the best photo is rarely among the skipped ones.
- What the bad picks have in common: figures of speech taken literally ("my stomach dropped" gave a model of a stomach; "three changes save money" searched an engine with three cylinders), a name lost on the way to the search (antennas on some other tower, not the Eiffel Tower), and things the list lacks (a bucket of soapy water, a tyre with little air).
- The face rule did not catch a family photo with a well-known politician in it: the faces were small.

## Where that leaves it
Changing how photos are chosen from this list does little. Left to try:
- **A stock library.** Checked on 31 December 2026: [Pexels](https://www.pexels.com/api/) hands out no new keys. [Pixabay](https://pixabay.com/api/docs/) does, one per person with an account, 100 requests a minute, the source has to be shown, and it says the key is for requests made by real people, not mass automatic ones.
- **Better search words** for figures of speech, judged on a fresh set of sentences.

## Pixabay, the same 40 sentences (written before the run)
Same search words as today's arm. Pixabay (`image_type=photo`, `safesearch=true`), its first 14 hits, then the app's chooser as it stands (`look.py`). No fallback when Pixabay finds nothing. Both arms mixed and rated again, one judge. Same pass rule: good +8 or more, bad halved, Spanish not worse.

### Result
| 40 sentences | good | loose | bad | no photo | Spanish (12): good / bad |
|---|---|---|---|---|---|
| today (free list) | 17 | 14 | 7 | 2 | 6 / 3 |
| Pixabay | 20 | 14 | 3 | 3 | 8 / 1 |

- **Fails the pass rule on "good" (+3, asked +8).** It passes on wrong photos (7 to 3, under half) and on Spanish.
- Looked at afterwards, not planned: taking today's photo where Pixabay had none usable (3 sentences) would give 22 good, 15 loose, 3 bad, 0 without.
- One judge, who could probably tell the two sources apart by their look, so only half blind. The same judge's earlier ratings of today's photos came out the same again (17 / 14 / 7 / 2).
- Downloads are limited: fetching 14 640 px photos per sentence was refused (HTTP 429). The small previews are not, so the choice is made from previews and one photo is fetched per sentence. Whole run 193 s for 40 sentences.
- The key is per person and sits in the address of each call. It must stay on a server or on that person's computer, never in the app or the repository.

