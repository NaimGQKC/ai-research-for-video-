# Web version: what to build

Read this first if you work on the web version. You need nothing from the owner's laptop. Written 31 December 2026.

## Two ways to use it (decided by the owner, 31 December; this comes before anything below that disagrees)

| | Only on your own computer | From your phone and the website |
|---|---|---|
| What they give | their job and email | an account: email and password |
| Why | to know who uses it | it is online, so others must not get in |
| Who does the work | their computer | still their computer, signed in to the same account |

- **Third way, on our cloud:** see the next part. Then their filmed clip has to be uploaded, so ask them first. No payments in the first version.
- From the phone they write, press make, watch, ask for fixes and get told when a video is ready; the computer does the work and sends the result back. The computer must be on and awake.
- The website sends the "your video is ready" email or notification. No app passwords: the Google-style app password box in today's laptop app goes away once the website can send that email.
- The filmed clip stays on their computer. The finished video passes through the website so the phone can play it.
- Collecting job and email needs a short plain note saying why, and a way to be deleted. Confirm an address with a code before emailing it.
- It has to be very simple for someone who is not technical.

## Making videos on our cloud (decided by the owner, later on 31 December; newer than the table above)

For people who do not want their own computer to do the work, or have none that can. Same engine, same screens, same ways to fix a video. The address will be `app.` in front of the owner's consulting domain; the existing website stays as it is.

- **Free first try:** they film on the page, get one short video of themselves (about 8 seconds), then may get the app. Proposed, to stop people uploading somebody else's face: record there, reading a line shown on screen, no file upload for the free try.
- **Their face and voice are kept** so they never film twice, on the web and after getting the app (with their account). Only to make their own videos, never to train anything. A button deletes everything. A free try without an account is deleted after 7 days.
- **Prices:** not decided yet; the owner will say. Build no payments yet. One cheaper plan will put a small logo on the video. The app on their own computer stays free.
- **Marketing emails** only with a separate box, unticked, that the person ticks themselves.
- **Photos** may come from Pixabay: the server asks with the owner's key (never in the page or the repository), shows that they come from Pixabay, keeps answers for 24 hours and stores the chosen photos itself.
- The cheapest rented graphics card that does the job is enough: people are told by email when it is ready.

## Problem reports and how people use it (asked by the owner, 31 December)

**Automatic, after one yes.** Asked once, at sign-up or first start, in plain words ("Help us fix things: the app tells us when something breaks and which buttons you use. Never your face, voice or words."), with a switch to turn it off. No yes, nothing is sent. Europe requires the question.

- **Problems** are sent the moment they happen: a failed step, a page error, a video much slower than promised, the same button pressed again and again, leaving halfway. Step, error, app version, kind of computer. Grouped, limited per computer, and the owner is emailed (the address is a server setting, never in the code).
- **Movement,** website and laptop app alike: screens opened, buttons tapped, how long, where people give up; on the website also click and scroll heatmaps. Use a free tool with a European server and every text and video masked.
- **Never:** film, face, voice, words, file names or paths, names, the email address inside an event.
- A list of open faults that a daily scheduled check can read, so they get picked up and fixed.
- Say all of this on the privacy page.

## What it is
A free tool that makes short vertical videos of **you** talking. You film yourself once (45 seconds). From then on you type what you want to say and get a finished video: your face, your voice, pictures, captions. In English and in Spanish.

The promise: what HeyGen makes you pay for, free and as often as you want, for people who are not technical. Any subject, any trade. The person's own words are used word for word.

There are two ways to run it:

| | Status |
|---|---|
| On your own Windows computer | works, code in `harness/product/app` (screens) and `harness/product/connector` + `harness/product/social` (the engine) |
| **In the browser, on a server with a graphics card** | **to be built: this brief** |

The engine needs a graphics card. **It cannot run on Vercel or in your chat.** So build everything around it, with a pretend engine, until a real one is connected.

## Build this, in this order
1. **The screens, as a web app**, clickable from start to end with the pretend engine.
2. **The server part**: sign-in, storage, a queue of jobs, and the calls listed below.
3. **The pretend engine**: takes a job, reports its steps for about a minute, returns a sample video without a real person in it (an animated drawing is fine).
4. **A door for the real engine**: one worker takes one job at a time (`next job`, `progress`, `done`, `failed`), signed with a secret key. The owner's laptop or a rented card can be that worker later.
5. Phone size as well as desktop. Most people will film with their phone.

Not now: payments, teams, an editor with a timeline, posting to social networks, an ideas feed.

## The screens
Copy the behaviour of `harness/product/app/index.html`. All texts are in `harness/product/app/words.js`, English and Spanish: reuse them, and change only what is about "this computer" or "Windows".

| Screen | What the person does |
|---|---|
| 1. Film yourself | records 45 seconds or chooses a file, gives a name, ticks that it is them |
| 2. Now excited (can be skipped) | 15 seconds, used for the first sentence of each video |
| 3. Is this you? | hears the copied voice: "That's me" or "That's not me" |
| 4. Write | chooses who is in the video (or films a new look), types 8 to 160 words |
| 5. This is your video | sees all scenes; taps a picture to change it; chooses one of three weights; opens More choices (talking speed, seconds of face, times the mouth is drawn, big words) |
| 6. Making | progress, time left, listens to the voice early. **Online: "We'll email you when it's ready."** |
| 7. Watch | names the file, saves it, shares it, chooses to be told when videos are ready (phone, email), copies the text for the post, or changes something. No posting buttons: the owner tried them and did not want them |
| 8. What should change? | taps any scene for another picture; types directly in the sentences; one button makes all changes at once |
| 9. My videos | all videos and people; delete a video; forget a person |

## The calls
Every call is `POST /api/NAME` with a JSON body, and on the laptop an `X-App` header with the page's token (online, sign-in replaces it). An error is `{"error": "code"}`; the sentences for the codes are under `err` in `words.js`. The working versions are in `harness/product/app/app.py`.

| Call | Sends | Gets back |
|---|---|---|
| `home` | nothing | `people: [{id, name, langs, energy, poster}]`, `videos: [{id, topic, state, seconds, weight, url, poster}]` |
| `film?yes=1&name=…` | the film itself | `{id}`; add `of` (a person) for another language, `energy` for the excited film |
| `person` | `i` | `{id, name, state: working, ready, stored or failed, step, sound (the copied voice to listen to), left (tries left), why, tips, energy: {state, why}}`; `stored` means they said "that's me" |
| `person_yes`, `person_again`, `person_away` | `i` | keep the voice, try another one, forget the person |
| `words` | `text, who` | a plan: `{script, seconds, minutes: {feather, middle, heavy}, shots: [{show, say, text, picture, can, acted}]}` |
| `plan` | `k` (the script) | the same plan again |
| `dress` | `k` | the plan with pictures found for it, under a **new `script` id**: use that one from then on |
| `pictures` | `q, lang` | `{list: [{title, small, words}]}` |
| `picture` | `k, shot, title, small` | the plan with another picture, again under a new `script` id |
| `own_picture` | the image itself | `{title, small}` |
| `minutes` | `k, face, passes` | `{feather, middle, heavy}` in minutes |
| `make` | `k, weight, face, speed (calmer, same or faster), passes` | `{id}` |
| `video` | `i` | `{state, step, worked, left, ahead, sound, url, poster, post, name, person, before, undone, why, bad, lines: [{say, unsure}], cards: [{n, kind, at, to, still, say, text, picture}]}` (kind: photo, acted or face) |
| `change` | `i, pictures: {scene: {title, small}}, lines: [{say, new}]` | all changes in one job; an empty `new` means: say it again |
| `moment` | `i, what: "redraw", at, to` | draws the mouth of one scene again |
| `back`, `stop`, `go_on`, `away` | `i` | the version before, stop, continue, delete |
| `mail_set`, `mail_off`, `mail_where` | | laptop only: email a finished video to the person's own address with their app password. Online: the server sends the "your video is ready" email itself, no password needed |
| `line_tries` | `i`, `say`, `more` | one line said three new ways without touching the video: `state` working / ready / failed, then `takes` (files with addresses) and `now` (the line as it is). The chosen file goes to `change` as `lines: [{say, new: "", take}]`. Refused as `gpu_busy` while a video is being made |
| `save`, `to_phone`, `choose_folder`, `phone`, `show`, `lid`, `warm`, `idea` | | laptop only (files, folders, OneDrive, local writer). Online: a download, a share button and the upload links instead |

States of a video: `waiting`, `making`, `finished`, `failed`, `stopped`. Steps while making: `waiting`, `voice`, `face`, `finish`.

Weights: feather = 1 pass, about 6 seconds of face; middle = 2 passes (the normal choice); heavy = 4 passes, more tries of the voice. A 20-second video takes about 5 to 11 minutes on one graphics card like an RTX 2080, so it is **always a job in a queue, never a waiting web request**.

## Rules that are decided
- **Simple before everything.** Somebody of 50 does it alone, with nothing to learn. Few words, no technical words, no English on the Spanish pages.
- **Look:** black, big type, real video as the main thing, yellow `#ffd60a` for the one main button. No blocks of flat colour, no template look.
- **Never limit what people write.** Their own text is used word for word. Our writing help is only an offer.
- No "made with AI" label on the video. A line on the watch screen recommends switching on the app's own AI setting.
- **Faces and voices are the most private thing there is.** They are stored privately, never behind an open link, and links run out. "Forget this person" must really delete the film, the face and the voice, with no bin (the laptop app only moves them to the Windows bin and keeps the finished videos: online, ask the person what should happen to their videos). Nothing is used to train anything. Only your own face, or somebody who said yes.
- No real person's face, name or voice on public pages, in tests or in this repository without that person's yes. **The owner has not yet agreed to a public video of themselves: ask first.** No invented customers, numbers or reviews.
- Budget: 0 euros. Free plans only. Do not rent anything, enter a card, or put anything live without the owner's yes.
- This repository is **public**: no keys, no films, no voices, no email addresses.

## Choices left open: suggest one, briefly, before building
- Where it lives. The owner has a consulting site and wanted this project under `/research` there: ask for it.
- Which service for sign-in, storage and queue (free plan, private files, data in Europe).
- How much a visitor may make for free online. A card costs roughly 2 to 3 cents a video when rented (`docs/research/74-cheapest-cloud.md`, calculated, never tried).

## Where to look
| For | Read |
|---|---|
| The screens and texts | `harness/product/app/index.html`, `words.js`, `app.py` |
| What HeyGen's screens do well and badly | `docs/research/109-heygen-walkthrough.md` |
| What to build into the app, and why | `docs/research/105-what-to-build-into-the-app.md` |
| Why people want this | `docs/research/95-why-people-want-this.md` |
| All results, with what was withdrawn | `docs/RESEARCH_REPORT.md` |

`CLAUDE.md` in the root is about the research on the laptop (graphics card, Windows). The owner wants short answers in simple words, and one question at a time. The rest of that file does not concern the web version.

## Done means
Somebody who has never seen it goes from filming to a finished sample video on a phone, in both languages, without asking anything; every button was really pressed; closing the page in the middle loses nothing.
