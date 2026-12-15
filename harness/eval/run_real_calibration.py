"""Run closure_metric on real speech clips (video+audio) with Whisper transcripts. Prints/writes the 'what good looks like' baseline.
Usage: python run_real_calibration.py OUT.csv tr_es.json es tr_en.json en  (dir with clips given by paths inside the json keys)"""
import sys, json, csv, pathlib, os
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import closure_metric as cm
out = sys.argv[1]; rows = []
for tr, lang in zip(sys.argv[2::2], sys.argv[3::2]):
    for wav, text in json.load(open(tr, encoding="utf-8")).items():
        v = pathlib.Path(wav).with_suffix(".mp4")
        r = cm.evaluate(v, text, lang); r["lang"] = lang; rows.append(r)
        print({k: (round(x, 3) if isinstance(x, float) else x) for k, x in r.items() if k != "video"}, flush=True)
keys = sorted({k for r in rows for k in r}, key=lambda k: (k != "video", k))
with open(out, "w", newline="") as f: w = csv.DictWriter(f, keys); w.writeheader(); w.writerows(rows)
