# 92. What MoneyPrinterTurbo teaches us (29 December 2026)
**The owner:** learn from that project, from what people say about it, Reddit and so on. Our focus stays the person's own face.

**Read directly:** its README and script prompt, the most wanted and most discussed GitHub issues, one full-day test ([P0ssum, Substack](https://hodlerchronicles.substack.com/p/i-tested-moneyprinterturbo-so-you)), YouTube's [rule page](https://support.google.com/youtube/answer/1311392?hl=en).
**Not read:** Reddit itself refuses automatic readers. Two threads are known only through [a review site](https://moneyprinterturbo.app/moneyprinterturbo-review) that sells an online version of the tool.
**Not found:** any numbers showing that its videos get many views. 151,000 GitHub stars show interest in the tool, not in the videos.

## What people say
| Complaint or wish | Source | Us |
|---|---|---|
| The pictures do not fit the words. An opossum video showed squirrels, cheetahs and elephants | [test](https://hodlerchronicles.substack.com/p/i-tested-moneyprinterturbo-so-you), [303](https://github.com/harry0703/MoneyPrinterTurbo/issues/303), [66](https://github.com/harry0703/MoneyPrinterTurbo/issues/66), [1183](https://github.com/harry0703/MoneyPrinterTurbo/issues/1183) | every picture hangs on a word of the script; the face fills the rest, so no filler is needed |
| "AI video" promised, stock film delivered | [501](https://github.com/harry0703/MoneyPrinterTurbo/issues/501), 1183 | say plainly what is made: voice and lips |
| Flat computer voice | test | the person's own voice |
| Same clip again and again | 66 | the face crop changes; check it |
| "Copy a viral video for me" (closed as out of scope: rights, cost) | [651](https://github.com/harry0703/MoneyPrinterTurbo/issues/651) | **chance:** borrow only the structure, with the person's own facts |
| Setup with several keys; voice service failing (many of the most discussed issues) | issue list | no keys needed by default |

## What it does better: copy this
1. One line in, finished video out. Ours still needs a hand-made story file.
2. Several versions in one go.
3. Text for the post and posting itself. The code is MIT.
4. It works on weak computers, because it never draws a face.
Its script prompt has nothing about the opening, a turn or keeping people. Ours has (doc 81). So its reach is ease of use, not storytelling.

## Why the face matters more now
YouTube does not pay for "AI-generated content made with generic or unoriginal templates ... without adding the creator's original, authentic insights". Creators reported a wave of channels cut off from 16 to 23 November 2026, many AI and faceless ([SLOP TV News](https://sloptvnews.com/youtube-demonetization-wave-ai-faceless-channels/); their own accounts, YouTube has not commented).
**This is a warning for us too:** the rule is about sameness, not about a missing face. Ten videos of one person built the same way are also a template.
A human presenter is seen as taking more responsibility than none or an AI one, which goes with trust ([study, 656 people in the first part](https://pmc.ncbi.nlm.nih.gov/articles/PMC12938081/)); people read a description, they did not watch real posts. If viewers notice that ours is made with AI, part of that may be lost.

## Done and next
- **Done:** `check.py` compares the order of shots with earlier videos of the same person in the same language and warns from 85 % alike.
- **Next:** (1) one line in, story out, with the free writer; (2) "make mine like this one": take the structure of a post that worked, never its words, pictures or claims; (3) three to five different layouts so that a series does not look stamped.
