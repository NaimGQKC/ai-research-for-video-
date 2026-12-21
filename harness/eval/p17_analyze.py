"""P17 analysis (matched audio; rule in docs/research/22-p17-matched-audio.md). Window ids look like en_driver_0 (clip_name + window index)."""
import csv, re, json, numpy as np
R = "results/round3/"; rng = np.random.default_rng(0)
def num(x):
    try: return float(x)
    except: return float("nan")
def sid(f):
    b = f.replace("\\", "/").split("/")[-1].replace(".mp4", ""); return re.sub(r"^(official|m\d+|src)_", "", b)
def load(a): return {sid(r["file"]): (num(r["lse_c"]), num(r["lse_d"]), num(r["av_offset"])) for r in csv.DictReader(open(f"{R}p17_sync_{a}.csv"))}
def boot(v, n=3000):
    v = np.asarray(v, float); b = [v[rng.integers(0, len(v), len(v))].mean() for _ in range(n)]; return [round(float(v.mean()), 3)] + np.percentile(b, [2.5, 97.5]).round(3).tolist()
d = {a: load(a) for a in ("official", "m7", "m24", "src")}
ids = sorted(i for i in d["official"] if all(i in d[a] and not np.isnan(d[a][i][0]) for a in d)); out = {"windows": len(ids), "dropped": sorted(set(d["official"]) - set(ids))}
for a in d: out[a] = {"LSE_C": round(float(np.mean([d[a][i][0] for i in ids])), 3), "LSE_D": round(float(np.mean([d[a][i][1] for i in ids])), 3), "offset_mean": round(float(np.mean([d[a][i][2] for i in ids])), 2)}
for tag, sel in (("all", ids), ("EN", [i for i in ids if i.startswith("en")]), ("ES", [i for i in ids if i.startswith("es")])):
    out["G_official_minus_m7_" + tag] = boot([d["official"][i][0] - d["m7"][i][0] for i in sel]); out["G_official_minus_m24_" + tag] = boot([d["official"][i][0] - d["m24"][i][0] for i in sel])
    out["src_minus_official_" + tag] = boot([d["src"][i][0] - d["official"][i][0] for i in sel])
G = out["G_official_minus_m7_all"]; DUB = 1.28   # dubbing gap from P13 (presenter, 36 sentences)
out["rule"] = {"leakage_supported_upper_below_0.64": bool(G[2] < 0.64), "gap_smaller_than_dubbing_by_0.5": bool(DUB - G[0] >= 0.5), "seam_blur_favoured_G_ge_0.9_lower_above_0.5": bool(G[0] >= 0.9 and G[1] > 0.5)}
out["verdict"] = "LEAKAGE SUPPORTED" if out["rule"]["leakage_supported_upper_below_0.64"] and out["rule"]["gap_smaller_than_dubbing_by_0.5"] else ("SEAM/BLUR FAVOURED" if out["rule"]["seam_blur_favoured_G_ge_0.9_lower_above_0.5"] else "INCONCLUSIVE")
json.dump(out, open(R + "p17_summary.json", "w"), indent=1); print(json.dumps(out, indent=1))
