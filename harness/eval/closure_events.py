"""Per-event lip closure for round 3 (protocol v2). Run in the syncnet env with ffmpeg on PATH.

python closure_events.py OUT_PREFIX ITEMS.tsv     ITEMS.tsv columns: id, path, lang, text
Writes OUT_PREFIX_events.csv (id, lang, letter, t, isolated, min_gap), OUT_PREFIX_clips.csv (id, lang, speech_s,
n_events, n_isolated, frames, face_found) and OUT_PREFIX_gaps.npz (lip gap at every speech frame, per id).
min_gap = smallest lip gap (inner-lip gap / mouth width) within +-0.08 s of the letter's centre.
Normalising by the fixed denominator D happens later (p1_analyze.py), pooled over both arms.
"""
import csv
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
import closure_metric as cm  # noqa: E402
from events import event_flags  # noqa: E402

WIN, ISO = 0.08, 0.25
prefix, items = sys.argv[1], sys.argv[2]
ev_rows, clip_rows, gaps = [], [], {}
for r in csv.DictReader(open(items, encoding="utf-8"), delimiter="\t"):
    try:
        gap, fps = cm.lip_gap(r["path"])
        wave, sr = cm.load_audio(r["path"])
        words = cm.norm_text(r["text"])
        lt = cm.letter_times(wave, sr, words)
        letters, flags = event_flags(r["text"], r["lang"])
        assert [c for c, _, _ in lt] == letters, "letter mismatch between aligner and event rules"
        t = np.arange(len(gap)) / fps
        speech = np.zeros(len(gap), bool)
        for _, a, b in lt:
            speech |= (t >= a) & (t <= b)
        gaps[r["id"]] = gap[speech & ~np.isnan(gap)]
        centres = [(a + b) / 2 for (_, a, b), f in zip(lt, flags) if f]
        n_iso = 0
        for (c, a, b), f in zip(lt, flags):
            if not f:
                continue
            mid = (a + b) / 2
            m = (t >= mid - WIN) & (t <= mid + WIN) & ~np.isnan(gap)
            if not m.any():
                continue
            iso = all(abs(mid - o) >= ISO for o in centres if o != mid)
            n_iso += iso
            ev_rows.append((r["id"], r["lang"], c, round(mid, 3), int(iso), float(gap[m].min())))
        clip_rows.append((r["id"], r["lang"], round(lt[-1][2] - lt[0][1], 3), len(centres), n_iso, len(gap),
                          round(float(np.mean(~np.isnan(gap))), 3)))
        print(r["id"], "events", len(centres), "isolated", n_iso, flush=True)
    except Exception as ex:  # keep going, record the failure
        print(r["id"], "FAILED", repr(ex), flush=True)
        clip_rows.append((r["id"], r["lang"], "", "", "", "", "FAILED " + repr(ex)[:80]))
with open(prefix + "_events.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["id", "lang", "letter", "t", "isolated", "min_gap"])
    w.writerows(ev_rows)
with open(prefix + "_clips.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["id", "lang", "speech_s", "n_events", "n_isolated", "frames", "face_found"])
    w.writerows(clip_rows)
np.savez(prefix + "_gaps.npz", **gaps)
