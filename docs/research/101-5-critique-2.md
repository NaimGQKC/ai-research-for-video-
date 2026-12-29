# 101-5. Critique of the website and the user flow (29 December 2026)

Step 5 of the loop in doc 101. I wrote neither 101-3 nor 101-4. I opened the sources myself today; repairs are made in both documents and listed at their ends. I am an AI, not a user.

## Verdict

Both documents are honest about what does not exist, and most of their sources hold. They contradicted each other exactly where a stranger decides (headline, minutes, what the computer check says), and the flow promised more than critique 101-2 allows. The proposed first version was too big: the question that matters most, "would a stranger call this *me* and post it?", needs no new program.

## 1. Contradictions

| # | Where | What clashed | Repaired to |
|---|---|---|---|
| 1 | Yes answer | 101-4: "Your computer can do this." 101-3: "should work". 101-2: 6 GB is only a guess | "Probably yes", in both |
| 2 | Unsure answer | 101-3 asks for the Task Manager, 101-4 for the small app | Task Manager until an app exists, then the app |
| 3 | No answer | 101-3 said "not yet" to a Mac, but forbids "coming soon" without a plan | "Not on this computer" |
| 4 | Privacy | 101-3: "Nothing is sent to us." 101-4 wanted to **count the "no"s** | Counting removed |
| 5 | Minutes | "9 to 15" against "about 12" | "9 to 15" on the page |
| 6 | Headline | Two different ones | Headline 1 of 101-3 |
| 7 | How many are lost | Both: 9 in 10. 101-2: about 4 visitors in 100 can run it | 96 in 100 of all visitors, 9 in 10 of those at a computer |
| 8 | "Today" | 101-4 read as if it existed; [Get the app] had no app behind it | Says which steps work today, and that they need ChatGPT or Claude |
| 9 | Order | 101-3 shows the check as section 3, but wants the videos in view above the answer | Answer opens under the button in section 1 |
| 10 | Filming again | 101-4: "we do not ask", yet steps 5 and 6 ask for a repeat | "Not on another day" |
| 11 | Voice taste in the browser | Offered to people who hear "no", and also on the leave-out list | "Later" |
| 12 | "Your film stays on your computer" | 101-4 sends it from the phone through our web page | Allowed only if nothing is stored on the way |
| 13 | Two tests, two headline comparisons | Same question asked twice | Only in 101-3 |

**Against the three lists of 101-2.** "As many as you want" is close to the forbidden "unlimited". It may stay, but only with the minutes in the same view. The line about HeyGen stays inside the safe list.

**Against the code.** "Nothing keeps the computer awake" was true this morning and is not now: `run.py` asks Windows not to sleep. Microsoft says this [cannot stop a person](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-setthreadexecutionstate) from putting it to sleep, for example by closing the lid. Not tested on a laptop left alone.

## 2. The eight claims

All opened on 29 December 2026.

| # | Claim | Mark | What the source says |
|---|---|---|---|
| 1 | A web page can usually read the graphics card's name | **weaker** | [MDN](https://developer.mozilla.org/en-US/docs/Web/API/WEBGL_debug_renderer_info): possible, but privacy settings can block it. Missed: [Firefox's code](https://raw.githubusercontent.com/mozilla-firefox/firefox/main/dom/canvas/SanitizeRenderer.cpp) turns every newer NVIDIA card into "GTX 980". It proves NVIDIA, not the memory |
| 2 | Two-chip laptops: Chrome uses the weak chip, a page cannot change it | **weaker** | [Chrome](https://developer.chrome.com/docs/web-platform/webgpu/troubleshooting-tips) says so for WebGPU, a newer way to draw. The older way (WebGL), which our check would use, is not covered. I found only old forum posts that point the same way. "Intel means maybe" is right |
| 3 | Firefox: 21 of 100 never got the whole file, 17 more did not install | **holds, old** | [Mozilla, 2009](https://blog.mozilla.org/metrics/2009/01/07/a-users-experience-when-downloading-firefox/). The 21 is worked out from bytes sent. A file of a few MB says little about several GB |
| 4 | Offers that are too good create doubt; naming costs helps | **holds; our use is weaker** | [RNZ](https://www.rnz.co.nz/news/top/530110/too-good-to-be-true-new-study-shows-why-people-reject-freebies), [BPS](https://www.bps.org.uk/research-digest/overly-good-deals-put-us). A free cookie was fine; *being paid* to eat it was not. So the study does not show that "free" scares people. I saw summaries, not the paper |
| 5 | Store apps show no unknown-program warning | **holds** | [Microsoft](https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/smartscreen-reputation). Missed: "small app first, big parts later" is [forbidden for .exe installers](https://learn.microsoft.com/en-us/windows/apps/publish/publish-your-app/msi/app-package-requirements) in the Store. The [MSIX package](https://learn.microsoft.com/en-us/windows/apps/publish/publish-your-app/msix/app-package-requirements) may be 25 GB, and Microsoft signs it. Whether ours runs inside one: untested |
| 6 | ChatGPT desktop takes a local tool by a pasted command; 60 s limit | **holds** | [OpenAI](https://learn.chatgpt.com/docs/extend/mcp.md). It names no plan. The [help page](https://help.openai.com/en/articles/12584461) says ChatGPT cannot reach local tools, but it describes the browser. Local tools in the list: [approved partners only](https://developers.openai.com/plugins/deploy/desktop-only) |
| 7 | Claude desktop: one file, double-click, Install; AI video not accepted in its list | **holds** | [File](https://claude.com/docs/connectors/building/mcpb.md), [any signed-in user](https://claude.com/docs/connectors/custom/add-unlisted.md) unless a company blocks it, [list rules](https://claude.com/docs/connectors/building/review-criteria.md) |
| 8 | Pocket TTS: copies a voice, speaks Spanish, runs in the browser, 146 to 212 MB | **holds; one size wrong** | [Makers](https://github.com/kyutai-labs/pocket-tts): code MIT, Spanish yes, browser versions only by others. [Weights](https://huggingface.co/kyutai/pocket-tts): CC-BY 4.0, login and conditions, no copying without clear consent. A [browser page](https://offlinetts.com/app/pocket/) loads 146 MB for Spanish, **198** for English. The 212 MB was a French version for desktop programs |

Also right: 25 % at VideoPeel (of views, a seller, people not described), 37.5 % of web visits by computer, HeyGen's "about five minutes". Not opened again: the twelve product pages in 101-3.

## 3. Three walks

I walked them on paper, through the finished flow. **Today all three end at the same place: nothing to download.**

**(a) Choir leader, 52, gaming PC borrowed from their child, no ChatGPT.** The check says "Probably yes". **Gives up at step 4, [Install].** It wants many gigabytes on somebody else's computer, and leaves their face and voice there. They would have to ask first. If the child says yes, the next wall is **[Write it for me]**: without ChatGPT or Claude nobody writes. And the PC goes home, so there is no second video.
*Lesson:* "borrow a computer" is good for one video, not for a habit. The missing writer is a real hole for exactly our person.

**(b) Pays for HeyGen, 24, laptop with an RTX 3060.** This card has [6 GB](https://www.nvidia.com/en-us/geforce/laptops/compare/30-series/), exactly our guessed limit, never tried. Chrome probably shows the weak chip, so: "Maybe". They manage the Task Manager. **Gives up at step 9, the wait.** They close the lid and go; the laptop sleeps, 15:10 passes, no message comes. HeyGen speaks of about five minutes. If they stay, they compare the result with what they already pay for.
*Lesson:* say "plugged in and open". This person tests our quality hardest, and can live with the installation.

**(c) From Instagram, on a phone.** Likes the video, presses **[Check my computer]**, reads that this is a phone. **Gives up there, within seconds.** Sending yourself a link is homework, and most own no fitting computer anyway.
*Lesson:* on a phone the first button must already say **[Send to my computer]**. No text rescues this visitor. Do not bring people from Instagram to this page; show it where people sit at gaming computers.

## 4. The first version

**What 101-4 proposed:** adding a person, a window with five screens, "hear yourself", keeping awake, a writer with a helper, and a check page; then five people.

**Something smaller: build nothing.** The tool already makes a video from a person's own words. A helper can add a person by hand, as was done for the only person stored so far. Five people, a paper with questions, a phone, a cable. This tests filming, likeness, waiting and real posting. It does *not* test whether they can use a window. That is fine: a perfect window is worthless if they say "that is not me".

**Something different: a second computer.** The tool has run on one laptop. If it fails on others, the website, the Store and the flow are all empty. One evening of installing by hand gives the real size, the real minutes and the first faults. A page with only the check would teach less: it counts cards, and only if we collect data, which we promise not to.

**Decision:** do both in the same week, before any window. Then build only what the five people stumbled over. The time a helper needs to add a person was never measured; measure it.

**Is "film first, words later" right? No.** Its reason was to fill the download. But words and filming together take about 7 minutes and fit inside 13, so either order fills it. Words first are easier, give a reason to face the camera, and let the voice's first sentence be their own. The price: they hear themselves about three minutes later. This is judgement, not proof, so three testers start with words and two with filming.

## 5. Deleted

- **Website:** the separate check section and the section about corrections (now half a sentence); headlines 4 and 5; the table for people who cannot run it; the email list; "How do you live from it?" and "Will it stay free?" (decided: it stays free; one line says why); the summary.
- **Flow:** one screen ("Hear yourself" and "Make my video" now sit on "Is this you?"); the voice taste in the browser; one test row; half the summary.
- **Could still go:** the twelve-page table in 101-3 and most of part 4 in 101-4. They are evidence, not text for visitors, so I left them.

**Still open, not repairable on paper:** a writer without ChatGPT or Claude; the phone's way to the computer without a server that keeps the film; the size of the download; help when it breaks (default: "nobody", said openly).

## 6. Three questions for the owner

| # | Question | My recommendation |
|---|---|---|
| 1 | Will you bring five people, and a second gaming computer for one evening, before we build a window? | **Yes** |
| 2 | May your face and videos stand on the public page? | **Yes**; without a real person there is no proof to show |
| 3 | May the app later go into the Microsoft Store under your name? | **Yes**; it is the only way found without the warning |
