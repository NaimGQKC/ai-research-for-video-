"""P26 microphone protection (rule in docs/research/32). Run from repo root."""
import csv, re, json, numpy as np
R = "results/round3/"; rng = np.random.default_rng(0); ARMS = ["official", "m7", "u7", "p7"]
def sid(f): return re.sub(r"^(official|[a-z]\d+)_", "", f.replace("\\", "/").split("/")[-1])[:-4]
D = {a: {sid(r["file"]): float(r["lse_c"]) for r in csv.DictReader(open(f"{R}p26_sync_{a}.csv")) if r["lse_c"]} for a in ARMS}
ids = sorted(set.intersection(*[set(v) for v in D.values()])); V = {a: np.array([D[a][i] for i in ids]) for a in ARMS}
B = [rng.integers(0, len(ids), len(ids)) for _ in range(4000)]
def ci(f): return [round(float(f(slice(None))), 3)] + np.percentile([f(b) for b in B], [2.5, 97.5]).round(3).tolist()
rec = lambda a, b: (V[a][b].mean() - V["m7"][b].mean()) / (V["official"][b].mean() - V["m7"][b].mean())
out = {"windows": len(ids), "LSE_C": {a: round(float(V[a].mean()), 3) for a in ARMS}, "p_minus_u_LSEC": ci(lambda b: (V["p7"][b] - V["u7"][b]).mean()),
       "R": {a: ci(lambda b, a=a: rec(a, b)) for a in ("u7", "p7")}, "R_p_minus_u": ci(lambda b: rec("p7", b) - rec("u7", b))}
out["sync_rule"] = bool(out["p_minus_u_LSEC"][1] > -0.2); out["mic_explains_gap"] = bool(out["R_p_minus_u"][0] >= 0.15 and out["R_p_minus_u"][1] > 0)
json.dump(out, open(R + "p26_summary.json", "w"), indent=1)
for k, v in out.items(): print(k, json.dumps(v))
