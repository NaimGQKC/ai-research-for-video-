# 101-4. The user flow: from hearing about it to the third video (29 December 2026)

**Grades:** A = independent data. B = the seller's data, or several voices. C = my judgement. Links were opened today; "doc" = our earlier report, not opened again.
**Nobody has walked this flow.** "Ours" = from our logs on one laptop; other times are estimates.

## 0. What is true today

| The flow needs | Today |
|---|---|
| Own words, word for word; changed line; Windows message when ready | **Works** (`my_script`, `change_line`, `run.py`) |
| "Write it for me" without ChatGPT or Claude | **Missing.** The tool has rules and a checker, but no writer |
| Adding a new person | **Missing.** Done by hand; the connector only knows people already stored |
| A window, an installer, a computer check, a save button | **Missing** |
| Going on after a restart | Only when somebody asks for the status |
| Keeping the computer awake | Built today (`run.py`). Closing the lid still puts it to sleep ([Microsoft](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-setthreadexecutionstate)); not tested on a laptop left alone |
| A second computer | Never tried |

## 1. The flow

**This is the finished tool.** Today only steps 5, 6 and 9 to 11 work, and only from inside ChatGPT or Claude. Later our own window leads; the chats are side doors (part 4).

| # | The person sees | The ONE thing they do | The tool meanwhile | Time | Goes wrong: words shown |
|---|---|---|---|---|---|
| 1 | **Web page** (101-3). "Videos of you. Free. As many as you want." Below: "One video took 9 to 15 minutes on our laptop." | **[Check my computer]** | Reads the name of the graphics card; nothing is sent to us | 30 s | On a phone the button is **[Send to my computer]** |
| 2 | **Probably yes / maybe / no.** "Probably yes. You would be one of the first." | **[Get it free]** | Nothing is downloaded yet | 15 s | *Maybe:* until the app exists, the Task Manager picture of 101-3; later "The small app looks properly, before any big download." *No:* "Not on this computer. It needs a strong NVIDIA card. Nothing is wrong with yours." |
| 3 | **Microsoft Store page** | Get, then Open | Installs only the small app | 2 min | "The Store did not open. Here is the link again." |
| 4 | **App: real check.** Card, driver, free disk, size, minutes | **[Install]** | Fetches the big parts, voice first; can be interrupted | 30 s, then 13 min for 10 GB at 100 Mbit/s, 27 at 50 (sum; **our size is not measured**) | "Not enough room: 6 GB more needed. Choose another drive, or free some space." |
| 5 | **"While that loads: what do you want to post?"** Two equal buttons: **[Say my own words]** **[Write it for me]** | Paste or type words, or one sentence | Writes; picks the kind of post itself; asks one question at most | 2-3 min | "That is 210 words. 160 fit in one video. Shorten it, or make two?" |
| 6 | **"You will say this. 24 seconds."** Tap a line to change it | **[Good]** | | 30 s | *Written by us:* "Nobody checked this number. Keep it?" *Own words:* no comment, ever |
| 7 | **"Now film yourself. Once, ever."** A code to scan | Scan, open the camera, talk about 75 s | Checks light, face and sound first, then each answer | 4 min | One reason, one repeat: "A bus went by. Not your fault. Tell me number 3 again?" |
| 8 | **"Is this you?"** 5 seconds of the clip, then their voice says the first line of step 6 | **[Yes, that's me. Make my video]** | Prepares face and voice (about 1.5 min, ours), then speaks, draws the mouth, adds pictures | 30 s | "Not like you? I'll try another part of your clip." "I hear two voices. Only you, please." **[Film that part again]** |
| 9 | **"Ready at about 15:10. You can close this window. Leave the computer on, plugged in and open."** | Nothing | Shows the steps done | 9-15 min (ours) | "Our mistake. I am doing it again. New time: 15:25." |
| 10 | **Windows message, then the video** | Watch, then **[Save video]** | Saves to Videos, opens the folder, copies the post text | 1 min | "I am not sure one word is clear. Listen to this line." |
| 11 | *If needed:* the lines of the video | Tap one line: **[Other words]** or **[Say it again]** | Makes only that line; the old video stays | about 4 min (ours, few tries) | "I can't say this name clearly. Write it as it sounds?" |
| 12 | **"Post it."** Three steps for the app they choose | Post it themselves | Never logs in anywhere | 2 min | "Upload refused? Save it again, smaller." |

**Words first, then film.** Both fit inside the download, so the download decides nothing. Words are easy and give a reason to face the camera; and the voice's first sentence is their own. The price: they hear themselves about three minutes later. Nobody has tested either order (C).

**Filming, step 7.** "Stand facing a window. Phone at eye height. Curtains or a sofa in the room. Nothing to learn by heart." Then questions, not a text to read (doc 93f): say your name and that this tool may make videos of you; what do you do; what do people get wrong about it; your craziest day. One small link: "I also post in another language". The voice needs a sample of each language, and we will not ask later.

**Phone, not laptop camera.** This clip is used forever, so quality counts more than one saved minute (C). The phone opens our secure web page, which checks light, shows the questions under the lens and sends the film to the computer. If it passes through a server of ours, "your film stays on your computer" is not true. This must be built (doc 93f).

**Posting, step 12.** The text ends with a recommended line: "Made with my AI double." The guide also recommends the app's own AI switch (doc 93e). Nothing is written on the video. Whether a line in the description satisfies EU law is still open.

**Next day.** One screen: "What do you want to post today?", the box, their last videos, three ideas.
**Third video.** Same screen. Only now, small and once: "Do you use ChatGPT or Claude? They can write for you." and "Which one did best? I'll make the next one like it."

### Counts (design; first post not included)

| | First video | Second video |
|---|---|---|
| Clicks and taps | about 14 | 4 |
| Decisions | 6: get it, install, own or written, words good, that's me, save | 2: words good, save |
| Typed words | about 15 for "write it for me"; own script 8 to 160, or paste | same |
| The person's own minutes | about 13 | 2-3 |
| Click to finished video | 27-33 min at 100 Mbit/s, 41-47 at 50, for an assumed 10 GB, **plus unpacking (unknown)** | 11-18 min |
| Posting | about 8 more taps, 2 min (doc 93e, not counted on a phone) | same |

Sum: 3.5 min to "Install", 13 download (filming and words fit inside), 1.5 preparing, 9-15 making.

## 2. Where people drop out

"Lost" = share of the people reaching that step. **All these shares are guesses (C);** the evidence says why.

| Rank | Step | Lost | Evidence |
|---|---|---|---|
| 1 | **Computer check** | about 9 in 10 of those at a computer, **96 in 100 of all visitors** | NVIDIA is the main chip in 14.1 % of Firefox computers (A, doc 101-1); 37.5 % of web visits come from a computer ([StatCounter](https://gs.statcounter.com/platform-market-share/desktop-mobile-tablet), November 2026, A). One in ten able, or fewer, is our estimate; "6 GB is enough" is a guess too |
| 2 | **Download and install** | about half | Firefox, a far smaller file: of 100 who started, about 21 never got the whole file (worked out from the bytes sent) and 17 more never installed ([Mozilla](https://blog.mozilla.org/metrics/2009/01/07/a-users-experience-when-downloading-firefox/), January 2009, B, old, approximate). No study on larger downloads found |
| 3 | **Filming** | about half | 25 % of views of a video request ended in a sent video in 2023 ([VideoPeel](https://learn.videopeel.com/en/articles/9153837-videopeel-2024-benchmark-report), B) |
| 4 | **Really posting** | about 4 in 10 | No number found (C) |
| 5 | **Coming back for a second** | unknown, large | No number found (C) |
| 6 | **The wait** | about 1 in 4 | No study on 10-minute waits found. HeyGen says [about five minutes](https://www.heygen.com/academy/video-agent/make-your-first-video-with-video-agent) for a first video (B), so we are slower |

### The three worst, two ways each

| Step | Way A | Way B | Choice |
|---|---|---|---|
| **Computer** | Say no early and kindly | Make it on a rented computer for them | **A.** B costs money, sends the face away and breaks "on your own computer" |
| **Download** | One big install, then start | Small app first, big parts behind it, voice part first, words and filming meanwhile | **B,** as a Store package (MSIX). As an .exe the Store [forbids](https://learn.microsoft.com/en-us/windows/apps/publish/publish-your-app/msi/app-package-requirements) installers that download the rest |
| **Filming** | Questions on the phone, checked live | "I already have a video of me" | **A,** with B as an equal small link. Old films often have music, cuts or other people |

## 3. The first ten minutes: "wow, that's me"

**True today:** nothing of ours runs before installing, so a stranger gets no wow at all. On **our** laptop, where all is installed, a person could film, and an 8-word sentence in their face and voice should follow about 6 to 8 minutes later. Calculated from logs (preparing 1.5 min; lips about 37 s per second of face; the rest about 3), never timed.

| Idea | When | What must be built | Verdict |
|---|---|---|---|
| **1. Hear yourself, in the web page.** Your voice says a fixed sentence | minute 2, also on phones and Macs | [Pocket TTS](https://github.com/kyutai-labs/pocket-tts), a small open voice model with Spanish. [Somebody else's page](https://offlinetts.com/app/pocket/) already copies a voice in the browser from 3 to 10 seconds; it loads 146 MB for Spanish, 198 for English | **Later.** Heavy on a phone, not our final voice, and a bad copy scares people off |
| **2. Hear yourself, in the app** (step 8) | about minute 12 | Voice part first: 2.45 GB, about 3 to 4 min at 100 Mbit/s, plus its program | **Yes** |
| **3. See your first sentence early** | 3 to 5 min into the first video (estimate) | Draw the opening first and show it while the rest is drawn. No extra computing; today the lips are often drawn in one go | **Yes** |

**On idea 1.** Its [weights](https://huggingface.co/kyutai/pocket-tts) are CC-BY 4.0; the original files need a login and agreeing to conditions; copying a voice without clear consent is forbidden.

**The check before the download** (101-3). On most two-chip laptops Chrome on Windows uses the weak chip ([Chrome](https://developer.chrome.com/docs/web-platform/webgpu/troubleshooting-tips), written about a newer way to draw). So Intel means "maybe", never "no".

## 4. From inside ChatGPT and Claude

**In both, our app must be installed first and the clip filmed in our app.** The chat replaces only steps 5, 6 and 9 to 11.

**In the chat:** "Make a video of me about X" → the AI shows only the spoken words → "Yes" → "Ready in about 12 minutes, you can close this" → Windows message → the video opens in the normal player.

| | ChatGPT | Claude |
|---|---|---|
| **Way in with a local tool** | Desktop app: Settings > MCP servers > Add server > name, STDIO, a command > Save > Restart ([docs](https://learn.chatgpt.com/docs/extend/mcp.md)) | Desktop app: one `.mcpb` file, double-click, Install ([docs](https://claude.com/docs/connectors/building/mcpb.md)). **We have not built that file** |
| **For a 50-year-old alone?** | No: they must paste a command | Probably, once the file exists |
| **Plan** | That page names none. Codex, which shares the setting, [includes Free and Go](https://help.openai.com/en/articles/11369540) | Any signed-in user; [no plan named](https://claude.com/docs/connectors/custom/add-unlisted.md) |
| **In the browser** | Not today: needs a public address or a [tunnel](https://developers.openai.com/apps-sdk/deploy/connect-chatgpt); the [help page](https://help.openai.com/en/articles/12584461) names only Business, Enterprise and Edu | Not today: needs a public address |
| **On the phone** | No (same help page) | Only with a public address |
| **Official list** | Local tools: [approved partners only](https://developers.openai.com/plugins/deploy/desktop-only) | Closed: tools that [make video or audio with AI](https://claude.com/docs/connectors/building/review-criteria.md) are not accepted |
| **Longest step** | 60 s by default, 10 s to start. `find_photos` may take up to 150 s, so it can be cut off | [240 s](https://claude.com/docs/connectors/building/index.md). Fine |

**Not possible in either:** filming, the computer check, a guaranteed "it is ready" on the phone. The words go to OpenAI or Anthropic, so never say "nothing leaves your computer" there.

**What works for everybody:** write with any chatbot, paste into **[Say my own words]**.

## 5. What we do not ask

| Not asked | Used instead |
|---|---|
| Account, email, password, card number | Nothing. The Windows message replaces the email |
| Length, shape | Length of the words; upright |
| Voice, mood, style, music, quality | Their own voice, calm; "normal"; no music |
| Kind of post | Chosen from their sentence; eight kinds |
| Who it is for | Guessed, shown as one line they can change |
| Pictures | Planned by the tool, about half face |
| True or made up | Their choice. Only the AI's own unproven facts get one line |
| Linked social accounts | They post themselves |
| Filming on another day | We repair with what we have |

We do ask, once: "is this you?" and "another language?".

## 6. The smallest first version

**Step A: build nothing.** Five people, our laptop. A paper with the filming tips and questions; their own phone and a cable; a helper adds the person by hand and starts the video with the tool that exists. Tell them all of this, and that the words go to Claude. Three choose words first, two film first. The questions: does a stranger say "that's me", and do they really post it?
**Same week, beside it:** install by hand on one second gaming computer, best a laptop with a 6 GB card. Write down size, minutes and every fault.

**Step B, only if A passes, in order**
1. **Add a person** without hand work: 25 pictures a second, voice sample with its written words, face prepared.
2. **One local window with four screens:** my words; film or choose a file, with "is this you?"; the wait with a clock time; the video with **[Save]** and tappable lines.
3. **Go on after a restart** without being asked.
4. **The check page.**

**Leave out:** Store, browser voice, live checks on the phone, sending the film by code, ChatGPT and Claude files, own photos, ideas, cloud, Mac.

**Open before release:** who writes without ChatGPT or Claude: a small writer inside the app (Spanish quality unknown), or copy and paste.

## 7. Test plan, cost 0

**Who:** five people of about 45 to 65, not friends of the project, English or Spanish speakers; at least two who never used ChatGPT and two who once filmed and never posted. Both steps. **Where:** a quiet room with a window, our laptop, their phone. About 75 minutes, then 20 minutes on another day.
**Before:** they agree to filming and to being watched. Everything is deleted afterwards unless they want to keep it.
**The helper says only:** "Make a video of yourself and save it." In step A the helper works the computer but gives no advice; in step B they may not help.

**Step A uses rows 2, 3, 5 and 8 only; step B, with five new people, all rows.** Written before the test; not to be changed afterwards.

| # | Task | Watch | Passed if |
|---|---|---|---|
| 1 | At home: open the check page | Probably yes / maybe / no; right or wrong? | 5 of 5 understand the answer. How many "yes" is **counted, not passed** |
| 2 | Film yourself | Minutes, repeats, sighs, giving up | 4 of 5 done in 6 min, at most one repeat; nobody stops |
| 3 | "Is this you?" and "Hear yourself" | First words and face | 4 of 5 say yes, it is me |
| 4 | Make a video. Three start with own words, two with "write it for me" | Where they stop; do they read the words? | 4 of 5 start it without help, within 5 min |
| 5 | Wait | Do they leave? Do they ask if it is broken? | 4 of 5 come back by the message alone; no video breaks |
| 6 | Change one line | Do they find it? | 4 of 5 without help |
| 7 | Save it, then show how you would post it | Do they find the file? | 5 of 5 save, 4 of 5 find it again |
| 8 | "Would you post this under your name?" | Yes, no, why | 3 of 5 yes. **Really posted: count it** |
| 9 | Another day, alone: second video | Minutes, clicks, help | 4 of 5 in under 4 min of own time |

**Stop rule:** if two of five give up at filming, or two say "that is not me", stop and repair that before building an installer.
**What it cannot show:** risks 1 and 2, the computer and the download. So a second round on their own computers must follow.
**Honest limit:** five people find the large faults, not the true share ([NN/g](https://www.nngroup.com/articles/how-many-test-users/): for numbers, at least 20). Even 4 of 5 only shows that probably more than a third would manage (my sum, 95 % one-sided).

## What I trust least

1. **The shares lost.** All mine.
2. **The download.** Installed on our laptop it is about 20 GB: programs 16.1 (measured today, unslimmed), models 3.8 (26 December). Since 29 December one program folder does the work of two: about 13 GB in all. Packed size and unpacking time are unknown; 10 GB may be too low.
3. **Filming by phone straight to the computer.** Not built or tried.
4. **Words before filming.** Two reports disagreed; step A tries both.

## The end, in short

**Counts:** first video about 14 clicks, 6 decisions, 15 typed words, 13 own minutes, roughly 30 to 50 minutes in all, plus unpacking. Second: 4 clicks, 2 decisions, 2-3 own minutes, 11 to 18 in all.
**Smallest first version:** no new program. Five people, our laptop, a helper; beside it one install by hand on a second computer.

## Changed after the critique (29 December 2026, doc 101-5)

- Words now come before filming; "Is this you?", "Hear yourself" and "Make my video" are one screen.
- First version: a test by hand and a second computer first, the window later.
- Headline, minutes and the three answers now match 101-3.
- "Count the no's" removed: 101-3 promises that nothing is sent.
- Lost at the computer check: 96 in 100 of all visitors, not only 9 in 10.
- Keeping awake is built, but a closed lid stops it: the text now says so.
- Store: only as MSIX. Pocket TTS: sizes corrected, moved to "later".
- "We never ask to film again" contradicted steps 7 and 8: now "on another day".
- Deleted: test row 10 (101-3 tests the headline), the longer summary.
