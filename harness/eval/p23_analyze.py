"""P23 (8 new faces) analysis; rules in docs/research/29-p23-eight-faces.md. Run from the repo root (needs numpy only)."""
import csv, re, json, numpy as np
R = "results/round3/"; rng = np.random.default_rng(0)
FACES = "es_marta es_jordi es_jesus es_gema en_kendra en_sudha en_william en_omar".split()
ARMS = {"matched": ["official", "m7", "j7", "w7"], "mismatch": ["official", "m7", "j7", "w7", "x7"]}
def sid(f): return re.sub(r"^(official|[a-z]\d+)_", "", f.replace("\\", "/").split("/")[-1])[:-4]
def load(c, a): return {sid(r["file"]): float(r["lse_c"]) for r in csv.DictReader(open(f"{R}p23_sync_{c}_{a}.csv")) if r["lse_c"]}
D = {c: {a: load(c, a) for a in ARMS[c]} for c in ARMS}
ids = {c: sorted(set.intersection(*[set(v) for v in D[c].values()])) for c in ARMS}
face = lambda i: i.rsplit("_", 1)[0]
def mean(c, a, sel): return float(np.mean([D[c][a][i] for i in sel]))
per = {}
for f in FACES:
    s = {c: [i for i in ids[c] if face(i) == f] for c in ARMS}
    if not s["matched"] or not s["mismatch"]: continue
    g = {c: mean(c, "official", s[c]) - mean(c, "m7", s[c]) for c in ARMS}
    rec = {a: (mean("mismatch", a, s["mismatch"]) - mean("mismatch", "m7", s["mismatch"])) / g["mismatch"] if abs(g["mismatch"]) > 1e-6 else float("nan") for a in ("j7", "w7", "x7")}
    per[f] = {"n": [len(s["matched"]), len(s["mismatch"])], "G_matched": round(g["matched"], 3), "G_mismatch": round(g["mismatch"], 3), "J": round(rec["j7"], 3), "Rw": round(rec["w7"], 3), "Rx": round(rec["x7"], 3)}
def boot(fun, n=4000):   # resample faces, then windows within each face
    fs = list(per); v = []
    for _ in range(n):
        pick = [fs[k] for k in rng.integers(0, len(fs), len(fs))]; sel = {}
        for c in ARMS:
            sel[c] = []
            for f in pick:
                w = [i for i in ids[c] if face(i) == f]; sel[c] += [w[k] for k in rng.integers(0, len(w), len(w))]
        v.append(fun(sel))
    full = fun(ids); return [round(float(full), 3)] + np.percentile(v, [2.5, 97.5]).round(3).tolist()
gap = lambda c: (lambda s: mean(c, "official", s[c]) - mean(c, "m7", s[c]))
rec = lambda a: (lambda s: (mean("mismatch", a, s["mismatch"]) - mean("mismatch", "m7", s["mismatch"])) / gap("mismatch")(s))
out = {"faces": len(per), "windows": {c: len(ids[c]) for c in ARMS}, "per_face": per,
       "G_matched": boot(gap("matched")), "G_mismatch": boot(gap("mismatch")), "G_mismatch_minus_matched": boot(lambda s: gap("mismatch")(s) - gap("matched")(s)),
       "J": boot(rec("j7")), "Rw": boot(rec("w7")), "Rx": boot(rec("x7")), "Rw_minus_Rx": boot(lambda s: rec("w7")(s) - rec("x7")(s))}
for c in ARMS: out["LSE_C_" + c] = {a: round(mean(c, a, ids[c]), 3) for a in ARMS[c]}
for lang in ("es", "en"):
    s = {c: [i for i in ids[c] if i.startswith(lang)] for c in ARMS}
    out["by_language_" + lang] = {"G_matched": round(gap("matched")(s), 3), "G_mismatch": round(gap("mismatch")(s), 3), "J": round(rec("j7")(s), 3), "Rw": round(rec("w7")(s), 3)}
nA = sum(v["G_mismatch"] - v["G_matched"] >= 0.5 for v in per.values())
withgap = [v for v in per.values() if v["G_mismatch"] > 0.3]; nB = sum(v["J"] >= 0.5 for v in withgap)
import glob
chin = [float(r["chin_detail"]) for p in glob.glob("C:/Users/anaim/ai-video-work/p23/mismatch/*/details.csv") for r in csv.DictReader(open(p)) if r["arm"] == "w7"]
out["chin_detail_w7_median"] = round(float(np.median(chin)), 3) if chin else None
out["rule_A"] = {"faces_meeting": nA, "need": 6, "pooled_above_0": bool(out["G_mismatch_minus_matched"][1] > 0), "pass": bool(nA >= 6 and out["G_mismatch_minus_matched"][1] > 0)}
out["rule_B"] = {"J_ge_0.6_low_above_0.4": bool(out["J"][0] >= 0.6 and out["J"][1] > 0.4), "faces_with_gap": len(withgap), "faces_J_ge_0.5": nB, "pass": bool(out["J"][0] >= 0.6 and out["J"][1] > 0.4 and nB >= min(6, len(withgap)) and len(withgap) >= 4)}
out["rule_C"] = {"Rw_ge_0.4_low_above_0.2": bool(out["Rw"][0] >= 0.4 and out["Rw"][1] > 0.2), "timing_ge_0.3": bool(out["Rw_minus_Rx"][0] >= 0.3 and out["Rw_minus_Rx"][1] > 0), "chin_ok": bool((out["chin_detail_w7_median"] or 0) >= 0.75)}
out["rule_C"]["pass"] = all(out["rule_C"].values())
json.dump(out, open(R + "p23_summary.json", "w"), indent=1)
for k, v in out.items(): print(k, json.dumps(v))
