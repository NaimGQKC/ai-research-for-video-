# 29 - P23: do the main findings repeat on 8 other people? (pre-registered 2026-12-22, before running)

Why: every result so far is one presenter. Faces: 8 openly licensed Wikimedia Commons speakers (4 Spanish, 4 English; 4 women, 4 men; sources and licences in `lit/H3_open_licence_face_videos.md`; downloads approved by the owner; used for research only, clips never published or shown as them saying anything). One 15 s segment each, chosen automatically for one stable face (`faces_proc/windows.json` outside the repo); four Spanish speakers wear headset microphones near the mouth (limit).
Setup per face: 5 windows of 3 s (frames 0, 75, 150, 225, 300 at 25 fps). Audio = the person's own voice. MATCHED: window k audio on window k. MISMATCHED: window k audio on window (k+2) mod 5. Arms: official paste, tight m7, m7 + generated jaw (j7). SyncNet LSE-C/D/offset on 640-px copies. 240 clips.
Pass rules (fixed now). G = LSE-C(official) - LSE-C(m7). J = (LSE-C(j7) - LSE-C(m7)) / G in the mismatched condition (face means). Intervals: bootstrap that resamples FACES (8 clusters), then windows.
A (mismatch effect repeats): G_mismatched - G_matched >= 0.5 on at least 6 of 8 faces, and the pooled difference has its 95 % interval above 0.
B (jaw effect repeats): pooled J >= 0.6 with the interval above 0.4, and J >= 0.5 on at least 6 of the faces that have G_mismatched > 0.3 (J is meaningless when there is no gap; those faces are listed).
Report per face and per language; report failures and dropped clips.
Limits: SyncNet only, 3 s windows, 5 windows per face, headset mics, lower resolution for two speakers, no human ratings.

**Amendment (2026-12-22, after seeing P22, before any P23 result):** P22 (presenter, fixed warp) gave warp recovery 0.53 (0.43-0.62), chin detail 1.03, wrong-timing -0.24. So the warp is added here as arm w7 (both conditions) and its wrong-timing control x7 (mismatched only); 360 clips.
C (warp repeats): pooled R(w7) = (LSE-C(w7)-LSE-C(m7))/G >= 0.4 with the 95 % interval above 0.2, AND R(w7) - R(x7) >= 0.3 with its interval above 0 (mismatched condition, face-cluster bootstrap); median chin detail of w7 >= 0.75.
