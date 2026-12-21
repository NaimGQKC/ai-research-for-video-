"""P20 analysis (own voice on mismatched footage; rule in docs/research/25-p20-own-voice-mismatch.md). Window ids look like en_driver_0 (clip_name + window index)."""
import csv, re, json, numpy as np
R = "results/round3/"; rng = np.random.default_rng(0)
def num(x):
    try: return float(x)
    except: return float("nan")
def sid(f):
    b = f.replace("\\", "/").split("/")[-1].replace(".mp4", ""); return re.sub(r"^(official|m\d+|src)_", "", b)
def load(a): return {sid(r["file"]): (num(r["lse_c"]), num(r["lse_d"]), num(r["av_offset"])) for r in csv.DictReader(open(f"{R}p20_sync_{a}.csv"))}
def boot(v, n=3000):
    v = np.asarray(v, float); b = [v[rng.integers(0, len(v), len(v))].mean() for _ in range(n)]; return [round(float(v.mean()), 3)] + np.percentile(b, [2.5, 97.5]).round(3).tolist()
d = {a: load(a) for a in ("official", "m7", "m24")}
ids = sorted(i for i in d["official"] if all(i in d[a] and not np.isnan(d[a][i][0]) for a in d)); out = {"windows": len(ids), "dropped": sorted(set(d["official"]) - set(ids))}
for a in d: out[a] = {"LSE_C": round(float(np.mean([d[a][i][0] for i in ids])), 3), "LSE_D": round(float(np.mean([d[a][i][1] for i in ids])), 3), "offset_mean": round(float(np.mean([d[a][i][2] for i in ids])), 2)}
for tag, sel in (("all", ids), ("EN", [i for i in ids if i.startswith("en")]), ("ES", [i for i in ids if i.startswith("es")])):
    out["G_official_minus_m7_" + tag] = boot([d["official"][i][0] - d["m7"][i][0] for i in sel]); out["G_official_minus_m24_" + tag] = boot([d["official"][i][0] - d["m24"][i][0] for i in sel])
G = out["G_official_minus_m7_all"]
import collections
out["offsets"] = {a: dict(sorted(collections.Counter(int(d[a][i][2]) for i in ids).items())) for a in d}
out["verdict"] = "WORD MISMATCH IS THE CAUSE" if (G[0] >= 0.64 and G[1] > 0.3) else ("VOICE/OTHER (mismatch not enough)" if G[2] < 0.64 else "BOTH/INCONCLUSIVE")
json.dump(out, open(R + "p20_summary.json", "w"), indent=1); print(json.dumps(out, indent=1))
