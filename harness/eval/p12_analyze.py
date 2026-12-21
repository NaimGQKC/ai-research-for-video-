"""P12 analysis (rules in docs/research/17-p12-reference-frame-test.md). Usage: python p12_analyze.py PREFIX_A PREFIX_B PREFIX_C  (prefixes from closure_events.py)."""
import csv, json, sys
import numpy as np
R = "results/round3/"; T = json.load(open(R + "t_fail.json"))["T_fail_q90"]
pairs = {r["id"]: r for r in csv.DictReader(open("C:/Users/anaim/ai-video-work/p1/audio/pairs.tsv", encoding="utf-8"), delimiter="\t")}
arms = dict(zip("ABC", sys.argv[1:4])); ev, clips, gaps = {}, {}, {}
for a, p in arms.items():
    ev[a] = {}
    for r in csv.DictReader(open(p + "_events.csv")): ev[a].setdefault(r["id"], []).append(r)
    clips[a] = {r["id"]: r for r in csv.DictReader(open(p + "_clips.csv"))}; gaps[a] = np.load(p + "_gaps.npz")
ids = sorted(set.intersection(*[set(clips[a]) for a in arms]))
ids = [i for i in ids if all(clips[a][i]["face_found"] not in ("", "0", "0.0") for a in arms)]
D = {lg: float(np.median(np.concatenate([gaps[a][k] for a in arms for k in gaps[a].files if k in ids and pairs[k]["lang"] == lg]))) for lg in ("en", "es")}
print("T_fail", round(T, 3), "D", {k: round(v, 4) for k, v in D.items()}, "sentences", len(ids))
rows = {a: {} for a in arms}
for a in arms:
    for i in ids:
        iso = [e for e in ev[a].get(i, []) if e["isolated"] == "1"]
        d = [float(e["min_gap"]) / D[pairs[i]["lang"]] for e in iso]
        g = gaps[a][i]
        rows[a][i] = (sum(x > T for x in d), len(d), float(np.percentile(g, 90)) if len(g) else float("nan"))
def share(a, sel): f = sum(rows[a][i][0] for i in sel); n = sum(rows[a][i][1] for i in sel); return f / max(n, 1)
pk = sorted({pairs[i]["pair"] for i in ids}); byp = {k: [i for i in ids if pairs[i]["pair"] == k] for k in pk}
rng = np.random.default_rng(0); boot = {"B-A": [], "C-A": [], "C-B": []}
for _ in range(3000):
    sel = [i for k in rng.choice(pk, len(pk)) for i in byp[k]]
    s = {a: share(a, sel) for a in arms}; boot["B-A"].append(s["B"] - s["A"]); boot["C-A"].append(s["C"] - s["A"]); boot["C-B"].append(s["C"] - s["B"])
out = {"sentences": len(ids), "events": {a: sum(rows[a][i][1] for i in ids) for a in arms}, "failed_share": {a: round(share(a, ids), 3) for a in arms},
       "p90_opening_median": {a: round(float(np.nanmedian([rows[a][i][2] for i in ids])), 3) for a in arms}}
for lg in ("en", "es"):
    sel = [i for i in ids if pairs[i]["lang"] == lg]; out["failed_share_" + lg] = {a: round(share(a, sel), 3) for a in arms}
for k, v in boot.items(): out[k] = np.percentile(v, [2.5, 50, 97.5]).round(3).tolist()
print(json.dumps(out, indent=1)); json.dump(out, open(R + "p12_summary.json", "w"), indent=1)
