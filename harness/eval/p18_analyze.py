"""P18: silence-referenced audio extrapolation (rule in docs/research/23). SyncNet part here; mouth-opening p90 and the artefact look are done separately."""
import csv, re, json, numpy as np
R = "results/round3/"; rng = np.random.default_rng(0)
def load(w): return {re.sub(r"^m7_", "", r["file"])[:-4]: (float(r["lse_c"]), int(float(r["av_offset"]))) for r in csv.DictReader(open(f"{R}p18_sync_w{w}.csv")) if r["lse_c"]}
D = {w: load(w) for w in ("1.0", "1.5", "2.0")}; ids = sorted(set.intersection(*[set(v) for v in D.values()])); out = {"sentences": len(ids)}
B = [rng.integers(0, len(ids), len(ids)) for _ in range(3000)]
for w in ("1.0", "1.5", "2.0"):
    v = np.array([D[w][i][0] for i in ids]); out["w" + w] = {"LSE_C": round(float(v.mean()), 3), "offsets": {str(o): sum(D[w][i][1] == o for i in ids) for o in sorted({D[w][i][1] for i in ids})}}
for w in ("1.5", "2.0"):
    d = np.array([D[w][i][0] - D["1.0"][i][0] for i in ids]); c = np.percentile([d[b].mean() for b in B], [2.5, 97.5])
    out["gain_w" + w] = [round(float(d.mean()), 3)] + c.round(3).tolist(); out["sync_rule_w" + w] = bool(d.mean() >= 0.3 and c[0] > 0)
json.dump(out, open(R + "p18_summary.json", "w"), indent=1); print(json.dumps(out, indent=1))
