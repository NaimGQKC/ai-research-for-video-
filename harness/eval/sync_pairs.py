"""Paired LSE-C difference between two arms, bootstrap over faces then clips.  python sync_pairs.py NEW BASE OUT.json SYNC.csv [SYNC.csv ...]   (files named ARM_ID.mp4)"""
import csv, json, os, sys
import numpy as np
new, base, out = sys.argv[1:4]; S = {}; missing = []
for t in sys.argv[4:]:
    for r in csv.DictReader(open(t, encoding="utf-8")):
        arm, i = os.path.basename(r["file"])[:-4].split("_", 1)
        if r["lse_c"]: S[(arm, i)] = float(r["lse_c"])
        else: missing.append(r["file"])
face = lambda i: "presenter" if i[:4] in ("enre", "enph", "esre", "esph") else i.rsplit("_", 1)[0]
ids = sorted(i for a, i in S if a == new and (base, i) in S); faces = sorted({face(i) for i in ids}); assert ids
d = {f: np.array([S[(new, i)] - S[(base, i)] for i in ids if face(i) == f]) for f in faces}; rng = np.random.default_rng(28)
boot = [np.concatenate([rng.choice(d[f], len(d[f])) for f in rng.choice(faces, len(faces))]).mean() for _ in range(20000)]; lo, hi = np.percentile(boot, [2.5, 97.5])
res = {"new": new, "base": base, "clips": len(ids), "unscored": missing, "lse_c_new": round(np.mean([S[(new, i)] for i in ids]), 3), "lse_c_base": round(np.mean([S[(base, i)] for i in ids]), 3),
       "diff": round(float(np.concatenate(list(d.values())).mean()), 3), "ci95": [round(float(lo), 3), round(float(hi), 3)], "rule_lower_bound_above_-0.10": bool(lo > -0.10), "per_face": {f: round(float(v.mean()), 3) for f, v in d.items()}}
json.dump(res, open(out, "w"), indent=1); print(json.dumps(res))
