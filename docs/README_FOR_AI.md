# Start here (for an AI or a person reading this repo cold)

Project: research on whether short talking-head video (English and Spanish) can be made on one ordinary laptop (RTX 2080 Super 8 GB, EUR 0, open weights) at a quality that holds up for picky clients. Product comes last. Status on 2026-12-18: a cheap recipe passes the owner's eye on a hard face; speed work, more faces and an independent audit are next.

## Read in this order
1. `docs/DAY_SUMMARY_2026-12-18.md` - one page: where we started, what changed, what is next.
2. `docs/RESEARCH_REPORT.md` - **the master report**: setup, how much to trust each metric, every experiment with numbers, claims table (what can and cannot be said), withdrawn claims, gaps before a paper, roadmap, where files are. Source for LinkedIn posts or a paper.
3. `docs/JOURNAL.md` - the day-by-day story in plain language, including every owner verdict by eye and every mistake.
4. `docs/RESEARCH_RULES.md` - binding rules (pre-registered pass rules, controls, owner's blind eye is final, claims need sources).
5. `docs/research/` - detail by topic: `01` plan, `02` first MuseTalk results, `03` landscape, `05` lip-closing measurements (partly retracted), `07` overnight results, `10-round3-protocol.md` (pre-registered tests P1-P9 and deviations), `11/12` prompt for other AIs and triage of their ideas, `13-novelty-check.md` (what is already known), `14-timing-10s.md` (time and memory).
6. `CLAUDE.md` - handoff notes and current state for the local Claude session.

## The result in one paragraph
Keep MuseTalk 1.5's own generated mouth, but confine it to a small mouth-only mask pasted onto the real video frame (rest of the frame stays the original pixels). By the owner's blind eye this clearly beats MuseTalk's own lower-half paste-back (less diffusion, wrinkles kept, teeth good) on a hard face. No training, no mouth library; about 7 % more time. A borrowed-real-mouth method (P5-P7) was crisper but twitched and did not beat the simple recipe. Limits: one face, one rater, one run; the tight paste is a known design pattern (not a new method).

## Where the code and numbers are
- `harness/product/tight_inference.py` - the recipe on full-size video, with per-stage timing (run from the MuseTalk folder in the musetalk env).
- `harness/finetune/` - experiments (`tight_paste_eval.py` P8, `replace*_eval.py` P7, `seq_transfer.py` P6, `transfer_eval.py` P5, `light_sharp.py`, fine-tuning scripts).
- `harness/eval/` - metrics (closure, SyncNet scoring, batch generator, P1 analysis). `harness/testset/` script bank. `harness/overnight/` unattended runners and the heat guard. `harness/windows/` installers.
- `results/ledger.csv` - one row per run; `results/round3/` - scores of P1-P9 (keys named `*_private.csv` are blind-test answer keys, ignore unless auditing).
- Not in git: model weights, footage and all clips (`C:\Users\anaim\ai-video-work\`), so the repo has code, numbers and write-ups only.

## Ready-to-paste prompt
"Read `docs/README_FOR_AI.md`, then `docs/RESEARCH_REPORT.md` and `docs/JOURNAL.md` in this repo. Treat every claim tagged [unverified] as unchecked and follow `docs/RESEARCH_RULES.md`. Then answer: <your question>."

## Things to know
- The repo is public. It names the presenter (Steve Kaufmann, Wikitongues, CC BY-SA 4.0); clips of him saying words he did not say stay private and are not in the repo.
- Everything is one face (hard: older, many wrinkles), one rater (the owner), one run unless a line says otherwise.
- Do not push from an unattended job: the GitHub sign-in popup used to hang earlier; the push on 2026-12-18 worked with `GIT_TERMINAL_PROMPT=0` and a timeout.
