# Heat, right pictures, engagement (night of 2026-12-27)
The owner: about 10 hours of free time for the laptop. Push for engagement first, then time; quality is good enough. Show nothing before it is a finished video.

## 1. P63: less heat without administrator rights (rules written before the run)
Where the lip step of `social/v4` lost its time: 533 s for 128 calls, 388 s of them inside the network = 3.0 s per call, against 1.9 s on a cool card (P61). 30 pauses at 87 C.
A lower clock for the card (`nvidia-smi -lgc`) is refused without administrator rights; it stays open until the owner can click.
Idea: processor and graphics card share the same heat pipes. A program that waits for the card normally spins one processor core at full speed. Two settings that our own program may set for itself: wait asleep (CUDA "blocking sync") and ask Windows for the economical processor speed (EcoQoS).
Test (`harness/eval/bench_heat.py`): the same network call again and again, warmed up to 84 C first, then 150 s of clock time including all pauses. A = as now, B = both settings, C = as now but pausing at 86 and going on at 82 C. Order A B C C B A. Laptop otherwise idle.
Taken if at least 5 % more calls per minute in the mean AND in both rounds. Two rounds only: a small gain cannot be shown this way.

**Result (03:00): both fail.** Calls per minute, two rounds each: A 21.5 / 17.9, B 18.2 / 17.8, C 15.4 / 14.8. The first round ran on a cooler laptop, so A's lead over B is mostly order. All results identical in the numbers they compute. The spinning core is real (about one of 16 threads) but does not matter; my guess was wrong. C tells more: pausing more often (23 and 31 instead of 10 pauses) costs a fifth of the speed.

### P64: many short breaths instead of long freezes (rules before the run)
A freeze lasts until the next look 2 s later; meanwhile the chip falls from 87 to 76 C although the big metal cooler hardly changes, so the cooler gets less heat to carry away than it could. D = the program itself waits before a call until the chip is below 85 C, looking every 0.05 s; the guard at 87 C stays on. Order: one round thrown away, then A D D A.
Taken if at least 5 % more calls per minute in the mean AND the worse D beats the better A.

**Result (03:10): fails.** After one round thrown away: A 17.7 / 16.8, D 16.8 / 16.5 calls per minute. All six ways of scheduling the work end near the same average power, 101 to 107 W at 84 C: that is what this laptop can carry away. So once it is warm, only less energy per call or fewer calls help. Less energy per call = lower clock = the administrator click. **Heat scheduling is closed.**

## 2. What four research helpers found (2026-12-27; read by them, not all checked by me)
**MoneyPrinterTurbo** (source read at commit 7baedf9, 2026-12-26). A stock-film assembler. Its script prompt has no rule for an opening, for length or for keeping people. By default it asks for 5 search words for the whole video and shuffles the clips; no picture is tied to a sentence, and nothing checks whether a clip fits. Wrong footage is one of its commonest complaints. Its music files come "from YouTube videos": not to be used. It encodes the picture three times. Taken over as ideas: timed picture searches (ShortGPT), several openings on one body and a results log (ClipForge), a check before export (OpenMontage). ClipForge and OpenMontage are AGPL: ideas only, no code.

**What is known about engagement**
| Finding | Strength |
|---|---|
| Instagram: watch time, likes and sends count most; sends slightly more for reaching strangers (its head, January 2025) | statement of the platform |
| Instagram, 2 December 2026: realistic AI video without a label is no longer recommended to new people; the label itself is said not to matter | statement, through TechCrunch |
| TikTok, 1.1 million posts, 2,749 labelled: labelled ones get 7 to 8 % fewer likes at equal views | medium to strong |
| Too many shots hurt: best near 12 per minute in 1,200 Reels, worse at 24; same shape in 2,511 product clips | correlation only, twice |
| Average Reel is watched for 8.5 s, so the point must come early | seller of analytics, large sample |
| Awe and anger raise sharing (6,956 newspaper articles) | medium, not video |
| Music, sound effects, caption style, loops | no good evidence found |
| "71 % decide in 3 seconds", "85 % watch without sound", "8 second attention" | no source found |

**Own data later:** YouTube gives a curve of where people leave (100 points per video, about 15 minutes of set-up by the owner); Instagram gives skip rate, average watch time, sends and saves, no curve (20 to 30 minutes); TikTok gives nothing useful to a private program. About 25 to 33 posts per version are needed to tell two openings apart; ten posts can only show a disaster.

**Pictures:** Pexels, Coverr and Pixabay have upright film but need a free key made by the owner. SigLIP 2 (Apache licence, 1.5 GB) could rank search results against the sentence on the laptop.

## 3. What changed in the pipeline because of it
- `hooks`: several openings, one body; each becomes a finished video. Only the opening costs extra voice and lips.
- 8 shots instead of 13 in the rocket story; the control-room photo is gone, because it showed a room for crewed flights, not this rocket's.
- `split` shots (picture above, face below) and a headline in the first second.
- Sounds: the same whoosh at every cut is replaced by three lengths at every second change; thud and explosion only where the story has one.
- `check.py`: 13 rules, each with the grade of its evidence. It checks the plan, it cannot promise viewers.
- Sound, captions and graphics are made while the graphics card draws the lips; the picture is encoded once instead of twice.

## 4. P65: work that is done for nothing in the lip step (rules before the run)
In `social/v5` (three openings, 470 frames, 1,038 s, 65 pauses): reference frames encoded 470 times although only 93 are different (51 s); a paste and a video file inside LatentSync that the product throws away (36 s plus the file).
Now each different reference is encoded once and the throw-away paste is skipped. Test: one short part of `v5` drawn both ways, same seed. Taken if the drawn faces differ by less than 1 grey level of 255 on average in the mouth region; the difference cannot be exactly zero, because encoding adds a tiny random part.

**Result (03:25): taken, now the default.** 56 frames: the old way twice gives exactly the same faces; old against new differ by 0.010 grey levels on average, 0.018 in the lower half, 0.030 in the worst frame (limit 1). Encoding the references 3.7 to 1.0 s, second paste and file about 8 s to almost nothing. For a clip like `v5` this should save about 80 of 1,038 s; the network itself (752 s) is untouched.

## 5. Three more stories and less waiting (2026-12-27, 03:25 to 04:25)
| Set (three videos each) | Face frames | Lip step | Everything | Sync distance / confidence |
|---|---|---|---|---|
| `v5` rocket | 470 | 1,038 s | 1,306 s | 7.48 / 7.83 |
| `v6` "is this AI?" | 406 | 840 s | 997 s + about 130 s voice and word times | 7.08 / 7.68 |
| `v7` "stop asking for likes" | about 520 | 1,027 s | 1,302 s | 7.18 / 8.30 |
| `v6b` = `v6` with more face, new maker | about 420 | 819 s | **1,011 s, all steps** | 7.21 / 7.73 |
| `v8` estate agents, new maker | see plan | 1,042 s with loading | **1,162 s, all steps** | 7.31 / 8.06 |

**The new maker:** the lip program loads while the voice is made; a take is checked while the next one is spoken; the checker also finds the word times (100 words of `v5` and 70 of `v4` identical to the old way, 87 of `v6` at most 0.04 s off). Voice and word times 70 s instead of about 100; the wait for the lip program to load is gone. Highest graphics memory in the whole run, desktop included: 4.9 GB, for the short time when both models are loaded.

**Faults found by looking at the finished videos, repaired before sending:** headlines wider than the screen (now shrunk to fit), a list that stayed empty for three seconds (now dashed boxes with question marks), a number that landed when the shot was nearly over, 12 seconds without the face in `v6`.

**Fact check stop that worked:** the writer refused "98,000" because the notes say 98,038. The estate agent story (`v8`) rests on Levitt and Syverson (2008); later studies explain part of the gap away, and the post text says so.

## 6. Real photos and three new stories (2026-12-27, 07:10 to 09:00; the owner allowed reasonable downloads)
**Where the photos come from.** Wikimedia's search was overloaded and Openverse stops after a few questions without an account, the Library of Congress refuses programs. What works: Wikimedia's category lists (`photos.py cat "Category"`) and NASA's library. Only public domain and CC0 are accepted; title, licence and page are kept for the credits.
**Choosing the story by its photos** worked much better than looking for photos for a finished story: Apollo 12 (the lightning bolt was photographed), the White House as an empty shell (1950), the Empire State Building at night, Sears catalogue houses.
**New drawings:** a photo, darkened and slowly moving, behind any drawing (`back`); a tower whose windows light up; a board of warning lights; a switch with a noisy line that becomes clean.

| Video | Openings | Face frames | Lip step | Everything | Sync distance / confidence |
|---|---|---|---|---|---|
| `v9` Apollo 12 | 3 | 444 | 945 s | 1,072 s | 7.14 / 7.64 |
| `v11` White House | 3 | 422 | 948 s | 1,071 s | 7.10 / 8.78 |
| `v10` Empire State | 3 | 404 | 975 s | 1,089 s | 8.30 / 6.96 |
| `v12` house from a catalogue | 1 | 319 | 731 s | **797 s** | 7.59 / 7.74 |

One video with one opening therefore takes 13 minutes; two more openings cost about 5 minutes together. `v8` (estate agents) was redrawn with photos in 255 s without new voice or lips.

**Facts, checked before writing.** Apollo 12: struck 36.5 and 52 s after launch; the engineer was not 24, as popular articles say (born 1943), so no age is given. Empire State Building: 23 % rented in the first year, lights left on in empty space, viewing deck about 2 million dollars, as much as the rent (all Willis and Friedman 1998, through Wikipedia). White House: piano leg 1948, split beam, interior removed, outer walls kept. Sears: more than 70,000 houses 1908 to 1942, more than 30,000 parts each, records destroyed.

**Faults found by looking and listening, repaired:** a voice line that failed eight times because "Depression. In the" runs together (reworded; good lines are now kept when another fails); captions that said other words than the voice, because a line was reworded after it had been recorded (the maker now notices and records it again); "1 years" on the way to 3; a label over the title of a catalogue; a photo that stood for five seconds right after the opening.

**Why the Empire State set scores lower on sync (one pair, a hint only).** Same voice files on another stretch of footage (frame 678, as in `v9`): 8.03 / 7.16 instead of 8.30 / 6.96. That closes only a small part of the gap to the other sets, and `v11`, which starts almost at the same place as `v10` (frame 11), scores best of all. So the footage is not the main reason; what remains is the spoken lines themselves (not tested). The version on frame 678 is the one kept. Lips 845 s, everything without the voice 962 s.

**Speaking speed.** The owner's own 30 s sample has 83 words, about 166 a minute; the generated lines run at 213 to 225. One copy of `v12` was made with the same recordings stretched to 87 % speed, pitch kept (`v12s`): 195 words a minute, 29.8 s instead of 26.2 s, everything without the voice 846 s, sync 7.83 / 7.46 against 7.59 / 7.74 (one pair, a hint only). Two house limits are touched: one picture stands 4.1 s, and the length is at the 30 s limit. Whether slower is better is for the owner's ear, then for viewers.
