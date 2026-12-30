# The app

Double-click `Videos of you.cmd`. A window opens; everything runs on this computer.

Film yourself once, say yes to your voice, type what you want to say, save the video.

| file | what it does |
|---|---|
| `app.py` | the small local server behind the window (only this computer can reach it) |
| `index.html`, `words.js` | the screens, and every sentence on them in English and Spanish |
| `person_add.py` | turns one film into a person: checks it, finds the best part of the voice, tracks the face |
| `writer.py` | optional: a rough script or picture ideas from a small writing model on this computer |
| `robot.mjs` | a pretend user that presses the real buttons, for testing |

The video itself is made by `../connector/run.py`, so it goes on when the window is closed. A crash gets one more try, one step at a time.

Known limits: photos come from free libraries that are sometimes busy (Openverse allows 10 searches a day without an account); then a card gets a soft still from the person's own film. There is no installer yet.
