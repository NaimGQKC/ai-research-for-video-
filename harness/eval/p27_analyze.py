"""P27 numbers (not the decision, which is the eye test): LSE-C(k10) - LSE-C(s7), bootstrap over faces then clips; corner check per face.
    python p27_analyze.py SYNC.csv HELD_DIR OUT.json"""
import sys, csv, glob, json, os, re
import numpy as np

sync_csv, held, out = sys.argv[1:4]
rows = list(csv.DictReader(open(sync_csv, encoding="utf-8")))
key = [k for k in rows[0] if k.lower() in ("file", "video", "path", "clip", "name")][0]
col = [k for k in rows[0] if "conf" in k.lower() or k.upper() == "LSE_C" or k.upper() == "LSE-C"][0]
sync = {}
for r in rows:
    m = re.match(r"(s7|k10)_(.+)\.mp4$", os.path.basename(r[key])); sync[(m[1], m[2])] = float(r[col])
chk = {}
for f in glob.glob(os.path.join(held, "check_*.csv")):
    for i, arm, share, mean, sharp in csv.reader(open(f)): chk[(arm, i)] = (float(share), float(sharp))
ids = sorted({i for _, i in sync})
face = lambda i: "presenter" if i[:4] in ("enre", "enph", "esre", "esph") else i.rsplit("_", 1)[0]
faces = sorted({face(i) for i in ids})
d = {f: np.array([sync[("k10", i)] - sync[("s7", i)] for i in ids if face(i) == f]) for f in faces}
rng = np.random.default_rng(27)
boot = [np.concatenate([rng.choice(d[f], len(d[f])) for f in rng.choice(faces, len(faces))]).mean() for _ in range(20000)]
res = {"clips": len(ids), "LSE_C_s7": float(np.mean([sync[("s7", i)] for i in ids])), "LSE_C_k10": float(np.mean([sync[("k10", i)] for i in ids])),
       "diff": float(np.mean(np.concatenate(list(d.values())))), "diff_95": [float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))],
       "sync_rule_met": bool(np.percentile(boot, 2.5) > -0.10),
       "per_face": {f: {"n": len(d[f]), "lse_diff": float(d[f].mean()),
                        **{f"{a}_flagged": float(np.mean([chk[(a, i)][0] for i in ids if face(i) == f])) for a in ("s7", "k10")},
                        **{f"{a}_corner_sharp": float(np.mean([chk[(a, i)][1] for i in ids if face(i) == f])) for a in ("s7", "k10")}} for f in faces},
       "flagged_mean": {a: float(np.mean([chk[(a, i)][0] for i in ids])) for a in ("s7", "k10")}}
json.dump(res, open(out, "w"), indent=1); print(json.dumps(res, indent=1))
