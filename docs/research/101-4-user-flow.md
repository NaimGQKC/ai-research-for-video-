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
| Keeping the computer awake | Nothing found in our code |
| A second computer | Never tried |

## 1. The flow

Our own window leads; ChatGPT and Claude are side doors (part 4).

| # | The person sees | The ONE thing they do | The tool meanwhile | Time | Goes wrong: words shown |
|---|---|---|---|---|---|
| 1 | **Web page.** A finished 10-second example. "Videos of you, without filming again. Free. Your own computer does the work, about 12 minutes a video on ours." | **[Check my computer]** | Reads the name of the graphics chip | 30 s | On a phone: "This runs on a Windows computer. Send yourself this page." **[Share]** |
| 2 | **Yes / not sure / no.** "Your computer can do this." | **[Get the app]** | Nothing is downloaded yet | 15 s | *Not sure:* "I can see only one of your graphics chips. The small app looks properly, before any big download." *No:* "Sorry, not on this computer. It needs Windows and an NVIDIA card with 6 GB. You did nothing wrong." |
| 3 | **Microsoft Store page** | Get, then Open | Installs only the small app | 2 min | "The Store did not open. Here is the link again." |
| 4 | **App: real check.** Card, driver, free disk, size, minutes | **[Install]** | Fetches the big parts, voice first; can be interrupted | 30 s, then 13 min for 10 GB at 100 Mbit/s, 27 at 50 (sum; **our size is not measured**) | "Not enough room: 6 GB more needed. Choose another drive, or free some space." |
| 5 | **"While that loads: film yourself. Once, ever."** A code to scan | Scan, open the camera, talk about 75 s | Checks light, face and sound first, then each answer | 4 min | One reason, one repeat: "A bus went by. Not your fault. Tell me number 3 again?" |
| 6 | **"Is this you?"** A still and 5 seconds of the clip | **[Yes, that's me. You may make videos of me]** | Prepares face and voice (about 1.5 min, ours) | 20 s | "I hear two voices. Only you, please." **[Film that part again]** |
| 7 | **"Hear yourself."** Their voice says a sentence they never said | **[Go on]** | | 20 s | "Not like you? I'll try another part of your clip." |
| 8 | **"What do you want to post?"** Two equal buttons: **[Say my own words]** **[Write it for me]** | Paste or type words, or one sentence | Writes; picks the kind of post itself; asks one question at most | 2-3 min | "That is 210 words. 160 fit in one video. Shorten it, or make two?" |
| 9 | **"You will say this. 24 seconds."** Tap a line to change it | **[Make my video]** | Speaks, draws the mouth, adds pictures | 30 s | *Written by us:* "Nobody checked this number. Keep it?" *Own words:* no comment, ever |
| 10 | **"Ready at about 15:10. You can close this. Leave the computer on."** | Nothing | Shows the steps done; keeps the computer awake | 9-15 min (ours) | "Our mistake. I am doing it again. New time: 15:25." |
| 11 | **Windows message, then the video** | Watch, then **[Save video]** | Saves to Videos, opens the folder, copies the post text | 1 min | "I am not sure one word is clear. Listen to this line." |
| 12 | *If needed:* the lines of the video | Tap one line: **[Other words]** or **[Say it again]** | Makes only that line; the old video stays | about 4 min (ours, few tries) | "I can't say this name clearly. Write it as it sounds?" |
| 13 | **"Post it."** Three steps for the app they choose | Post it themselves | Never logs in anywhere | 2 min | "Upload refused? Save it again, smaller." |

**Filming, step 5.** "Stand facing a window. Phone at eye height. Curtains or a sofa in the room. Nothing to learn by heart." Then questions, not a text to read (doc 93f): say your name and that this tool may make videos of you; what do you do; what do people get wrong about it; your craziest day. One small link: "I also post in another language". The voice needs a sample of each language, and we will not ask later.

**Phone, not laptop camera.** This clip is used forever, so quality counts more than one saved minute (C). The phone opens our secure web page, which checks light, shows the questions under the lens and sends the film straight to the computer. This must be built; the laptop alone cannot serve it, because browsers open the camera only on secure pages (doc 93f).

**Posting, step 13.** The text ends with a recommended line: "Made with my AI double." The guide also recommends the app's own AI switch, because Instagram and TikTok ask for it (doc 93e). Nothing is written on the video. Whether a line in the description satisfies EU law is still open.

**Next day.** One screen: "What do you want to post today?", the box, their last videos, three ideas.
**Third video.** Same screen. Only now, small and once: "Do you use ChatGPT or Claude? They can write for you." and "Which one did best? I'll make the next one like it."

### Counts (design; first post not included)

| | First video | Second video |
|---|---|---|
| Clicks and taps | about 15 | 4 |
| Decisions | 6: get it, install, that's me, own or written, make it, save | 2: make it, save |
| Typed words | about 15 for "write it for me"; own script 8 to 160, or paste | same |
| The person's own minutes | about 13 | 2-3 |
| Click to finished video | 27-33 min at 100 Mbit/s, 41-47 at 50, for an assumed 10 GB, **plus unpacking (unknown)** | 11-18 min |
| Posting | about 8 more taps, 2 min (doc 93e, not counted on a phone) | same |

Sum: 3.5 min to "Install", 13 download (filming and words fit inside), 1.5 preparing, 9-15 making.

## 2. Where people drop out

"Lost" = share of the people reaching that step. **All these shares are guesses (C);** the evidence says why.

| Rank | Step | Lost | Evidence |
|---|---|---|---|
| 1 | **Computer check** | about 9 in 10 | NVIDIA is the main chip in 14.1 % of Firefox computers (A, doc 101-1); 37.5 % of web visits come from a computer ([StatCounter](https://gs.statcounter.com/platform-market-share/desktop-mobile-tablet), November 2026, A). One in ten able, or fewer, is our estimate; "6 GB is enough" is a guess too |
| 2 | **Download and install** | about half | Firefox, a far smaller file: of 100 who started, about 21 never got the whole file and 17 more never installed ([Mozilla](https://blog.mozilla.org/metrics/2009/01/07/a-users-experience-when-downloading-firefox/), January 2009, B, old, approximate). No study on downloads of several GB found |
| 3 | **Filming** | about half | 25 % of views of a video request ended in a sent video in 2023 ([VideoPeel](https://learn.videopeel.com/en/articles/9153837-videopeel-2024-benchmark-report), B) |
| 4 | **Really posting** | about 4 in 10 | No number found (C) |
| 5 | **Coming back for a second** | unknown, large | Of those who installed Firefox, 49 % used it daily a month later ([Mozilla](https://blog.mozilla.org/metrics/2007/11/02/firefox%E2%80%99s-funnel-factor/), 2007, B) |
| 6 | **The wait** | about 1 in 4 | No study on 10-minute waits found. HeyGen says [about five minutes](https://www.heygen.com/academy/video-agent/make-your-first-video-with-video-agent) for a first video (B), so we are slower |

### The three worst, two ways each

| Step | Way A | Way B | Choice |
|---|---|---|---|
| **Computer** | Say no early and kindly, count the "no"s, give them the voice taste of part 3 | Make it on a rented computer for them | **A.** B costs money, sends the face away and breaks "on your own computer" |
| **Download** | One big install, then start | Small app first, big parts behind it, voice part first, filming meanwhile | **B.** The wait becomes the filming time |
| **Filming** | Questions on the phone, checked live | "I already have a video of me" | **A,** with B as an equal small link. Old films often have music, cuts or other people |

## 3. The first ten minutes: "wow, that's me"

**True today:** nothing of ours runs before installing, so a stranger gets no wow at all. On **our** laptop, where all is installed, a person could film, and an 8-word sentence in their face and voice should follow about 6 to 8 minutes later. Calculated from logs (preparing 1.5 min; lips about 37 s per second of face; the rest about 3), never timed.

| Idea | When | What must be built | Verdict |
|---|---|---|---|
| **1. Hear yourself, in the web page.** Speak 15 seconds; your voice says one of three fixed sentences | minute 2, also on phones and Macs | A small open voice model inside the page. [Pocket TTS](https://github.com/kyutai-labs/pocket-tts) copies a voice from a recording, speaks Spanish and has browser versions made by others. Reported size: [146 MB](https://offlinetts.com/app/pocket/) [search summary only] to [about 212 MB](https://huggingface.co/stephvax/pocket-tts-onnx) | **Best, but untested.** Not our final voice: a bad copy would scare people off |
| **2. Hear yourself, in the app** (step 7) | minute 8 to 10 | Voice part first: 2.45 GB, about 3 to 4 min at 100 Mbit/s, plus its program | **Yes** |
| **3. See your first sentence early** | 3 to 5 min into the first video (estimate) | Draw the opening first and show it while the rest is drawn. No extra computing; today the lips are often drawn in one go | **Yes** |

**On idea 1.** Its [weights](https://huggingface.co/kyutai/pocket-tts) are CC-BY 4.0, but the original files sit behind a login with conditions, and copying a voice without clear consent is forbidden. Fixed sentences and live microphone only keep misuse small (C). First step: the owner hears themself with it. If it is not clearly them, drop it.

**The check before the download.** A web page can usually read the chip's name ([MDN](https://developer.mozilla.org/en-US/docs/Web/API/WEBGL_debug_renderer_info)). Its memory we take from a list of names. On laptops with two chips, Chrome on Windows typically uses the weak one, and a page cannot change that ([Chrome](https://developer.chrome.com/docs/web-platform/webgpu/troubleshooting-tips)). So an Intel answer must lead to "not sure", never to "no".

## 4. From inside ChatGPT and Claude

Official pages read again today. **In both, our app must be installed first and the clip filmed in our app.** The chat replaces only steps 8 to 12.

**In the chat:** "Make a video of me about X" → the AI shows only the spoken words → "Yes" → "Ready in about 12 minutes, you can close this" → Windows message → the video opens in the normal player.

| | ChatGPT | Claude |
|---|---|---|
| **Way in with a local tool** | Desktop app: Settings > MCP servers > Add server > name, STDIO, a command > Save > Restart ([docs](https://learn.chatgpt.com/docs/extend/mcp.md)) | Desktop app: one `.mcpb` file, double-click, Install ([docs](https://claude.com/docs/connectors/building/mcpb.md)). **We have not built that file** |
| **For a 50-year-old alone?** | No: they must paste a command. Our app could write the setting for them, after asking (C, untested) | Probably, once the file exists |
| **Plan** | That page names none. Codex, which shares the setting, [includes Free and Go](https://help.openai.com/en/articles/11369540) | Any signed-in user; [no plan named](https://claude.com/docs/connectors/custom/add-unlisted.md) |
| **In the browser** | Not today: needs a public address or a [tunnel](https://developers.openai.com/apps-sdk/deploy/connect-chatgpt). The [help page](https://help.openai.com/en/articles/12584461) names only Business, Enterprise and Edu; [staff](https://community.openai.com/t/developer-mode-missing-from-security-login-on-chatgpt-pro/1402157.md) wrote "all eligible users" (1 October) | Not today: needs a public address. Then [all plans](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp), one own connector on Free |
| **On the phone** | Own tools: "No - web only" (same help page) | Only with a public address |
| **Official list** | Local tools: [approved partners only](https://developers.openai.com/plugins/deploy/desktop-only) | Closed: tools that [make video or audio with AI](https://claude.com/docs/connectors/building/review-criteria.md) are not accepted |
| **Longest step** | 60 s by default, 10 s to start. `find_photos` may take up to 150 s, so it can be cut off | [240 s](https://claude.com/docs/connectors/building/index.md). Fine |

**Not possible in either:** filming, the computer check, a guaranteed "it is ready" on the phone. The words go to OpenAI or Anthropic, so never say "nothing leaves your computer" there.

**What works today for everybody:** write with any chatbot, paste into **[Say my own words]**. A link that opens ChatGPT with our instructions typed in worked once, without a login (journal, 29 December).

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
| Filming or reading again | We repair with what we have |

We do ask, once: "is this you, and may we?" and "another language?".

## 6. The smallest first version

For five people, **on our own laptop, everything installed.** The question: do people film, like themselves, and make a second one alone?

**Build, in order**
1. **Add a person.** From a phone film to a stored person without hand work: 25 pictures a second, voice sample with its written words, face prepared.
2. **One local window with five screens:** film or choose a file; is this you; my own words; the wait with a clock time; the video with **[Save]** and tappable lines. The last three only call actions that exist.
3. **"Hear yourself"** after filming.
4. **Keep the computer awake,** and go on after a restart without being asked.
5. **"Write it for me",** with a helper behind it: the sentence goes to Claude on our laptop, the words come back. Tell the testers so.
6. **The check page.** One page, no download. Testers open it at home.

**Only after the test passes:** install by hand on one second computer, measure the real size, then the Store package.

**Leave out:** Store, browser voice, live checks on the phone (the helper looks), sending the film by code (cable is fine), ChatGPT and Claude files, own photos, ideas, cloud, Mac.

**Open choice before release:** who writes when there is no ChatGPT or Claude? Either a small writer inside the app (extra download, Spanish quality unknown) or the copy-and-paste way.

## 7. Test plan, cost 0

**Who:** five people of about 45 to 65, not friends of the project, English or Spanish speakers; at least two who never used ChatGPT and two who once filmed and never posted. **Where:** a quiet room with a window, our laptop, their phone. About 75 minutes, then 20 minutes on another day.
**Before:** they agree to filming and to being watched. Everything is deleted afterwards unless they want to keep it.
**The helper says only:** "Make a video of yourself and save it. I may not help."

**Written before the test; not to be changed afterwards.**

| # | Task | Watch | Passed if |
|---|---|---|---|
| 1 | At home: open the check page | Yes / not sure / no; right or wrong? | 5 of 5 understand the answer. How many "yes" is **counted, not passed** |
| 2 | Film yourself | Minutes, repeats, sighs, giving up | 4 of 5 done in 6 min, at most one repeat; nobody stops |
| 3 | "Is this you?" and "Hear yourself" | First words and face | 4 of 5 say yes, it is me |
| 4 | Make a video. Three start with own words, two with "write it for me" | Where they stop; do they read the words? | 4 of 5 start it without help, within 5 min |
| 5 | Wait | Do they leave? Do they ask if it is broken? | 4 of 5 come back by the message alone; no video breaks |
| 6 | Change one line | Do they find it? | 4 of 5 without help |
| 7 | Save it, then show how you would post it | Do they find the file? | 5 of 5 save, 4 of 5 find it again |
| 8 | "Would you post this under your name?" | Yes, no, why | 3 of 5 yes. **Really posted: count it** |
| 9 | Another day, alone: second video | Minutes, clicks, help | 4 of 5 in under 4 min of own time |
| 10 | Two lines beside the same video: "free, as many as your computer can make" and "you, without filming again" | Which one they would try | Counted only |

**Stop rule:** if two of five give up at filming, or two say "that is not me", stop and repair that before building an installer.
**What it cannot show:** risks 1 and 2, the computer and the download. So a second round on their own computers must follow.
**Honest limit:** five people find the large faults, not the true share ([NN/g](https://www.nngroup.com/articles/how-many-test-users/): for numbers, at least 20). Even 4 of 5 only shows that probably more than a third would manage (my sum, 95 % one-sided).

## What I trust least

1. **The shares lost.** All mine.
2. **The download.** Size and unpacking time were never measured. Models alone were 3.8 GB on 26 December and the programs around them are larger.
3. **Filming by phone straight to the computer.** Not built or tried.
4. **Order.** Doc 93g wanted the words before the filming. I film first to fill the download. If testers freeze at the camera, turn it round.

## The end, in short

**Flow:** check the computer, install while filming once, "is this you?", give your words, leave, get the video, save, post yourself.
**Counts:** first video about 15 clicks, 6 decisions, 15 typed words, 13 own minutes, roughly 30 to 50 minutes in all, plus unpacking. Second: 4 clicks, 2 decisions, 2-3 own minutes, 11 to 18 in all.
**Riskiest:** (1) the computer cannot run it, about 9 in 10; (2) the big download; (3) filming.
**Smallest first version:** our laptop, five screens in one local window: film, "is this you?", my words, wait, video with save and tappable lines; a helper writes for "write it for me"; plus a one-page computer check. No Store, no ChatGPT, no cloud. Five people, two visits, pass marks fixed now.
