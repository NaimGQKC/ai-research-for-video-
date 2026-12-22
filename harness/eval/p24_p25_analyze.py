"""P24 (presenter) and P25 (8 faces): warp variants. Usage: python p24_p25_analyze.py p24|p25. Rules in docs/research/30 and 31."""
import csv, re, sys, json, numpy as np
P = sys.argv[1]; R = "results/round3/"; rng = np.random.default_rng(0); ARMS = ["official", "m7", "w7", "u7", "s7"]
def sid(f): return re.sub(r"^(official|[a-z]\d+)_", "", f.replace("\\", "/").split("/")[-1])[:-4]
D = {a: {sid(r["file"]): float(r["lse_c"]) for r in csv.DictReader(open(f"{R}{P}_sync_{a}.csv")) if r["lse_c"]} for a in ARMS}
ids = sorted(set.intersection(*[set(v) for v in D.values()]))
group = (lambda i: i.rsplit("_", 1)[0]) if P == "p25" else (lambda i: "presenter")
faces = sorted({group(i) for i in ids})
def mean(a, s): return float(np.mean([D[a][i] for i in s]))
def rec(v, s): return (mean(v, s) - mean("m7", s)) / (mean("official", s) - mean("m7", s))
def sample():
    fs = [faces[k] for k in rng.integers(0, len(faces), len(faces))] if len(faces) > 1 else faces; s = []
    for f in fs:
        w = [i for i in ids if group(i) == f]; s += [w[k] for k in rng.integers(0, len(w), len(w))]
    return s
B = [sample() for _ in range(4000)]
def ci(fun): v = [fun(s) for s in B]; return [round(float(fun(ids)), 3)] + np.percentile(v, [2.5, 97.5]).round(3).tolist()
out = {"clips": len(ids), "LSE_C": {a: round(mean(a, ids), 3) for a in ARMS}, "R": {v: ci(lambda s, v=v: rec(v, s)) for v in ("w7", "u7", "s7")}, "R_minus_w7": {v: ci(lambda s, v=v: rec(v, s) - rec("w7", s)) for v in ("u7", "s7")}}
out["at_least_as_good_as_w7"] = {v: bool(out["R_minus_w7"][v][1] > -0.10) for v in ("u7", "s7")}
if P == "p25":
    out["per_face_R"] = {f: {v: round(float(rec(v, [i for i in ids if group(i) == f])), 3) for v in ("w7", "u7", "s7")} for f in faces}
    out["warp_repeats"] = {v: bool(out["R"][v][0] >= 0.4 and out["R"][v][1] > 0.2) for v in ("w7", "u7", "s7")}
json.dump(out, open(R + P + "_summary.json", "w"), indent=1)
for k, v in out.items(): print(k, json.dumps(v))
