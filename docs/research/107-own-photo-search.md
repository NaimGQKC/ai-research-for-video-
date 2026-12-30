# 107 The app's own photo search

Why: photos were the weakest part of the app. The free libraries it asked are fragile: Openverse allows 10 searches a day without an account; the search of Wikimedia Commons often answers "too busy", and on 30 December it did not answer us at all for about ten minutes. A photo was chosen by its title only: for "Sit down at the table" the app took a pencil sketch.

## What it does now
1. A list of free photos lies on the computer (`social/pack_build.py`). Source: PD12M by Spawning, 12.4 million pictures with descriptions, list under CDLA-Permissive-2.0, pictures on a server meant for bulk use. Kept: CC0 only, from Wikimedia Commons, at least 900 pixels on the short side, not described as art, old, printed or a specimen, at most 150 with the same two opening words. Result: 540,199 photos, 176 MB. Taken out as well: signs and cards with somebody's contact details (a search for "sold" had put another estate agent's name and phone number in the picture), nudity.
2. Search (`social/pack.py`), on the computer: 300 descriptions that share words, ordered by meaning (all-MiniLM-L6-v2, Apache 2.0), the best 14 looked at (24 when the person searches). The first sentence of the video counts too, so that "table" in a coffee story is a table with coffee. If the words find nothing, the first sentence is searched.
3. Looking (`social/look.py`): SigLIP base (Apache 2.0) sees whether the photo shows what was searched, fits the sentence, is a real photo and looks good. For this only the first 96 KB of a file are fetched: about 60 % of the files carry a small picture there. Only the chosen photo is fetched whole.
4. Spanish: opus-mt-es-en (Apache 2.0) turns words or whole sentences into English, 0.1 s each. So photos are found also when the computer is too small for the local writer: the sentence itself is searched.
5. Face moments get a photo too (`spare`). With little face, some of them become cards, and those were blurred screens before.
6. A photo that cannot be fetched leaves its card plain. Before, one such photo stopped the whole video.

## Measured (30 December, one laptop)
- 32 made-up sentences, list half built: all words of the search in one description: 14 of 32 found something. By meaning: 32 of 32 found something; by our own look at the photos about 27 of 32 fit. One judge (Claude), no control group.
- A search in the app: 7 to 9 s once the helper is open, 21 to 23 s the first time, while the list was being built at the same time.

- With the topic and the full list: 19 s for five photos instead of 31 s (all processor cores, 14 instead of 18 photos looked at). Tested by eye on four scripts, 20 sentences, no control group.
- Tests that stay: `harness/eval/p95_photos.py`, 30 checks, among them the helper killed in the middle of a search and a computer that switched off halfway through the photos.

## Limits
- The descriptions were written by a machine. Many photos are from the Philippines and Germany, some are plain snapshots.
- CC0 clears the photographer's rights, not those of people or brands in the picture. A person in a photo must not look like somebody who recommends the video.
- If the server of PD12M disappears, the app falls back to the old libraries, then to plain cards.

Also refused: photos that are nearly black (mean below 45 of 255) or nearly empty; of 1,124 fetched photos these were 80.
